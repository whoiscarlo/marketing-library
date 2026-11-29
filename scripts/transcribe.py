"""Get a transcript of a video, podcast or audio file, to summarize into a note.

    python3 scripts/transcribe.py "<YouTube URL, podcast URL or local file>"
    python3 scripts/transcribe.py "<URL>" --whisper      skip captions, always use Whisper

YouTube links use the video's own captions when it has English ones (fast,
free, no download). Anything else is downloaded as audio and transcribed on
this computer with Whisper: mlx-whisper on Apple Silicon Macs, openai-whisper
everywhere else. Audio never leaves the machine.

Output goes to ~/marketing-library-work/<name>/ (never inside the repo, which
is public): transcript.txt with [mm:ss] times, and info.json with the title,
link, channel and length for the note's frontmatter. Each run works in a fresh
folder and only replaces those two files once it has a transcript with speech
in it, so an old run's files are never mixed in.

Needs yt-dlp for URLs, and ffmpeg plus a Whisper for transcribing. See
.claude/skills/summarize-content/SKILL.md, "Set up transcribing".
"""
import argparse
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import urlparse

from notes import public_url

REPO = Path(__file__).resolve().parent.parent
WORK_ROOT = Path.home() / "marketing-library-work"
# Polite pacing so a home IP does not get rate limited. Never pass browser cookies.
YTDLP_PACING = ["--sleep-requests", "1", "--no-playlist"]
WHISPERS = (  # (command, default model): every installed one is tried in this order
    ("mlx_whisper", "turbo"),
    ("whisper", "turbo"),
)
# openai-whisper model names -> the mlx-whisper model with the same size.
MLX_MODELS = {
    "tiny": "mlx-community/whisper-tiny-mlx",
    "base": "mlx-community/whisper-base-mlx",
    "small": "mlx-community/whisper-small-mlx",
    "medium": "mlx-community/whisper-medium-mlx",
    "large": "mlx-community/whisper-large-v3-mlx",
    "turbo": "mlx-community/whisper-large-v3-turbo",
}
PIPX = "pipx (brew install pipx, or: sudo apt install pipx, or: python3 -m pip install --user pipx)"
INSTALL_HELP = {
    "yt-dlp": "brew install yt-dlp   (Windows or Linux: pipx install yt-dlp)",
    "ffmpeg": "brew install ffmpeg   (Windows: winget install ffmpeg, Linux: sudo apt install ffmpeg)",
    "whisper": f"pipx install mlx-whisper   on an Apple Silicon Mac, otherwise: pipx install openai-whisper\n"
               f"  pipx comes from {PIPX}, then run: pipx ensurepath",
}
CUE_TIME = re.compile(r"^(?:(\d+):)?(\d{2}):(\d{2})[.,]\d{3}\s+-->")
TAG = re.compile(r"<[^>]+>")


def run(command, quiet=True):
    """Run a tool. Returns (worked, output). With quiet=False its progress shows as it runs."""
    result = subprocess.run(command, text=True, encoding="utf-8", errors="replace",
                            capture_output=quiet)
    output = ((result.stderr or "") + (result.stdout or "")).strip()[-2000:] if quiet else ""
    return result.returncode == 0, output


def must_run(command):
    worked, output = run(command)
    if not worked:
        sys.exit(f"{command[0]} failed:\n{output}")


def need(tool):
    if not shutil.which(tool):
        sys.exit(f"{tool} is not installed. Install it with:\n  {INSTALL_HELP[tool]}")


def is_url(source):
    return urlparse(source).scheme.lower() in ("http", "https")


def stamp(seconds):
    minutes, seconds = divmod(int(seconds), 60)
    hours, minutes = divmod(minutes, 60)
    return f"{hours}:{minutes:02d}:{seconds:02d}" if hours else f"{minutes:02d}:{seconds:02d}"


def vtt_to_lines(vtt):
    """Caption file -> ["[mm:ss] text", ...].

    Reads whole cue blocks, so cue numbers, NOTE, STYLE and REGION blocks are
    never taken for speech. YouTube auto captions scroll: each cue repeats the
    line before it, or grows it word by word. So a line equal to the one just
    written is skipped, and a line that extends it replaces it. The same words
    said again later are kept."""
    lines, last_text = [], None
    for block in re.split(r"\n\s*\n", vtt.replace("\r\n", "\n")):
        rows = block.strip().split("\n")
        timing = next((index for index, row in enumerate(rows) if CUE_TIME.match(row.strip())), None)
        if timing is None:
            continue
        hours, minutes, seconds = CUE_TIME.match(rows[timing].strip()).groups()
        start = stamp(int(hours or 0) * 3600 + int(minutes) * 60 + int(seconds))
        for row in rows[timing + 1:]:
            text = html.unescape(TAG.sub("", row)).strip()
            if not text or text == last_text:
                continue
            if last_text and text.startswith(last_text + " "):
                lines[-1] = f"{lines[-1].split('] ', 1)[0]}] {text}"
            else:
                lines.append(f"[{start}] {text}")
            last_text = text
    return lines


def inside_repo(folder):
    # Lower case: macOS and Windows disks ignore case, so /users/x is /Users/x.
    folder_text, repo_text = str(folder).lower(), str(REPO).lower()
    return folder_text == repo_text or folder_text.startswith(repo_text.rstrip(os.sep) + os.sep)


def work_folder(source, chosen):
    if chosen:
        folder = Path(chosen).expanduser()
    else:
        name = Path(source).stem if not is_url(source) else source
        folder = WORK_ROOT / re.sub(r"[^A-Za-z0-9]+", "-", name).strip("-")[-60:]
    folder = folder.resolve()  # follows symlinks, so a link into the repo is caught
    if inside_repo(folder):
        sys.exit(f"Choose a work folder outside the repo: {REPO} is public.")
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def media_length(media):
    """Length in seconds from ffprobe (installed with ffmpeg), or None."""
    if not shutil.which("ffprobe"):
        return None
    worked, output = run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "csv=p=0", str(media)])
    try:
        return float(output.splitlines()[-1]) if worked else None
    except (ValueError, IndexError):
        return None


def info_fields(info, source):
    return {"title": info.get("title") or Path(source).stem,
            "source": public_url(info.get("webpage_url") or (source if is_url(source) else "")),
            "channel": info.get("channel") or info.get("uploader") or "",
            "length": stamp(info["duration"]) if info.get("duration") else ""}


def pick_captions(scratch, info):
    """Human English captions first, then YouTube's own English speech recognition.
    Auto "en" on a video in another language is a machine translation, so it is skipped."""
    human = sorted(lang for lang in info.get("subtitles") or {} if lang.startswith("en"))
    spoken_english = (info.get("language") or "en").lower().startswith("en")
    for lang in [*human, "en-orig", *(["en"] if spoken_english else [])]:
        path = scratch / f"media.{lang}.vtt"
        if path.exists():
            return path
    return None


def from_captions(url, scratch):
    """English caption lines and the info dict, or (None, info) when there are none."""
    worked, output = run(["yt-dlp", "--skip-download", "--write-info-json", "--write-subs",
                          "--write-auto-subs", "--sub-langs", "en.*,en", "--sub-format", "vtt",
                          *YTDLP_PACING, "-o", str(scratch / "media"), url])
    if not worked:
        print(f"Could not get captions, trying Whisper instead:\n{output[-500:]}")
        return None, {}
    info = read_json(scratch / "media.info.json")
    captions = pick_captions(scratch, info)
    lines = vtt_to_lines(captions.read_text(encoding="utf-8")) if captions else []
    return (lines or None), info


def download_audio(url, scratch):
    need("yt-dlp")
    must_run(["yt-dlp", "-x", "--write-info-json", *YTDLP_PACING, "-o", str(scratch / "media.%(ext)s"), url])
    media = next((path for path in scratch.glob("media.*") if path.suffix not in (".json", ".vtt")), None)
    if media is None:
        sys.exit(f"yt-dlp finished but saved no audio for {url}. Is it a page with one video or episode?")
    return media, read_json(scratch / "media.info.json")


def whisper_command(command, model, audio, out):
    if command == "mlx_whisper":
        return [command, str(audio), "--model", MLX_MODELS.get(model, model), "--output-format", "json",
                "--output-dir", str(out), "--verbose", "False"]
    return [command, str(audio), "--model", model, "--output_format", "json",
            "--output_dir", str(out), "--verbose", "False"]


def transcribe_audio(audio, scratch, model_override):
    """Try each installed Whisper until one writes a fresh transcript with speech in it."""
    installed = [(command, model) for command, model in WHISPERS if shutil.which(command)]
    if not installed:
        need("whisper")
    for command, model in installed:
        model = model_override or model
        out = Path(tempfile.mkdtemp(prefix=f"{command}-", dir=scratch))
        print(f"Transcribing with {command} ({model}). An hour of audio takes about 2 to 30 minutes, "
              "depending on the computer.", flush=True)
        worked, _ = run(whisper_command(command, model, audio, out), quiet=False)
        segments = read_json(out / "audio.json").get("segments") or []
        lines = [f"[{stamp(segment['start'])}] {segment['text'].strip()}"
                 for segment in segments if segment.get("text", "").strip()]
        if worked and lines:
            return lines
        print(f"{command} gave no transcript.", flush=True)
    sys.exit("No speech was found. Check the audio has talking in it, or try another --model.")


def from_whisper(source, scratch, model_override=None):
    need("ffmpeg")
    if is_url(source):
        media, info = download_audio(source, scratch)
    else:
        media, info = Path(source).expanduser().resolve(), {}
        if not media.is_file():
            sys.exit(f"Not a file: {media}")
    if not info.get("duration"):
        info = {**info, "duration": media_length(media)}
    audio = scratch / "audio.wav"
    must_run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(media), "-vn", "-ac", "1", "-ar", "16000", str(audio)])
    return transcribe_audio(audio, scratch, model_override), info


def save(folder, lines, fields):
    """Write both files next to their final names, then swap them in."""
    for name, text in (("transcript.txt", "\n".join(lines) + "\n"), ("info.json", json.dumps(fields, indent=2))):
        partial = folder / f".{name}.partial"
        partial.write_text(text, encoding="utf-8")
        os.replace(partial, folder / name)


def refuse_playlist(source):
    parsed = urlparse(source)
    if parsed.path.rstrip("/").endswith("/playlist"):
        sys.exit("That is a playlist link. Give one video link at a time.")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("source", help="YouTube or podcast URL, or a local audio or video file")
    parser.add_argument("--whisper", action="store_true", help="skip captions and transcribe the audio")
    parser.add_argument("--model", help="Whisper model: tiny, base, small, medium, large or turbo "
                                        "(default turbo; small is faster on slow computers)")
    parser.add_argument("--out", help=f"work folder (default: {WORK_ROOT}/<name>)")
    args = parser.parse_args()
    if is_url(args.source):
        refuse_playlist(args.source)
    folder = work_folder(args.source, args.out)
    scratch = Path(tempfile.mkdtemp(prefix=".run-", dir=folder))
    try:
        lines, info = None, {}
        if is_url(args.source) and not args.whisper:
            need("yt-dlp")
            lines, info = from_captions(args.source, scratch)
            print("Used the video's own captions." if lines else "No English captions found, using Whisper.")
        if not lines:
            lines, whisper_info = from_whisper(args.source, scratch, args.model)
            info = {**info, **whisper_info}
        save(folder, lines, info_fields(info, args.source))
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
    print(f"Transcript: {folder / 'transcript.txt'}\nDetails:    {folder / 'info.json'}")


if __name__ == "__main__":
    main()
