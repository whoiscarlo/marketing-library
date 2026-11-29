"""Get a transcript of a video, podcast or audio file, to summarize into a note.

    python3 scripts/transcribe.py "<YouTube URL, podcast URL or local file>"
    python3 scripts/transcribe.py "<URL>" --whisper      skip captions, always use Whisper

YouTube links use the video's own captions when it has them (fast, free, no
download). Anything else is downloaded as audio and transcribed on this
computer with Whisper: mlx-whisper on Apple Silicon Macs, openai-whisper
everywhere else. Audio never leaves the machine.

Output goes to ~/marketing-library-work/<name>/ (never inside the repo, which
is public): transcript.txt with [mm:ss] times, and info.json with the title,
link, channel and length for the note's frontmatter.

Needs yt-dlp for URLs, and ffmpeg plus a Whisper for transcribing. See
.claude/skills/summarize-content/SKILL.md, "Set up transcribing".
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
WORK_ROOT = Path.home() / "marketing-library-work"
# Polite pacing so a home IP does not get rate limited. Never pass browser cookies.
YTDLP_PACING = ["--sleep-requests", "1", "--no-playlist"]
WHISPERS = (  # (command, model): the first one installed is used
    ("mlx_whisper", "mlx-community/whisper-large-v3-turbo"),
    ("whisper", "turbo"),
)
INSTALL_HELP = {
    "yt-dlp": "brew install yt-dlp   (or: pip install yt-dlp)",
    "ffmpeg": "brew install ffmpeg   (Windows: winget install ffmpeg)",
    "whisper": "pip install mlx-whisper   on an Apple Silicon Mac, otherwise: pip install openai-whisper",
}
CUE_TIME = re.compile(r"^(\d+):(\d{2}):(\d{2})[.,]\d{3} --> ")
TAG = re.compile(r"<[^>]+>")


def run(command):
    result = subprocess.run(command, text=True, capture_output=True)
    if result.returncode != 0:
        sys.exit(f"{command[0]} failed:\n{(result.stderr or result.stdout).strip()[-2000:]}")
    return result.stdout


def need(tool):
    if not shutil.which(tool):
        sys.exit(f"{tool} is not installed. Install it with:\n  {INSTALL_HELP[tool]}")


def stamp(seconds):
    minutes, seconds = divmod(int(seconds), 60)
    hours, minutes = divmod(minutes, 60)
    return f"{hours}:{minutes:02d}:{seconds:02d}" if hours else f"{minutes:02d}:{seconds:02d}"


def vtt_to_lines(vtt):
    """Caption file -> ["[mm:ss] text", ...]. YouTube auto captions repeat each line
    as it scrolls, so a line already printed is skipped."""
    lines, seen, start = [], set(), 0
    for raw in vtt.splitlines():
        time_match = CUE_TIME.match(raw)
        if time_match:
            hours, minutes, seconds = (int(part) for part in time_match.groups())
            start = hours * 3600 + minutes * 60 + seconds
            continue
        text = TAG.sub("", raw).strip()
        if not text or text in seen or text.startswith(("WEBVTT", "Kind:", "Language:", "NOTE")):
            continue
        seen.add(text)
        lines.append(f"[{stamp(start)}] {text}")
    return lines


def work_folder(source, chosen):
    name = re.sub(r"[^A-Za-z0-9]+", "-", Path(source).stem if Path(source).exists() else source)
    folder = Path(chosen).expanduser().resolve() if chosen else WORK_ROOT / name.strip("-")[-60:]
    if folder == REPO or REPO in folder.parents:
        sys.exit(f"Choose a work folder outside the repo: {REPO} is public.")
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def save_info(folder, info, source):
    fields = {"title": info.get("title") or Path(source).stem,
              "source": info.get("webpage_url") or (source if source.startswith("http") else ""),
              "channel": info.get("channel") or info.get("uploader") or "",
              "length": stamp(info["duration"]) if info.get("duration") else ""}
    (folder / "info.json").write_text(json.dumps(fields, indent=2))


def from_captions(url, folder):
    """Download English captions only. Returns the info dict, or None when there are none."""
    run(["yt-dlp", "--skip-download", "--write-info-json", "--write-subs", "--write-auto-subs",
         "--sub-langs", "en.*,en", "--sub-format", "vtt", *YTDLP_PACING, "-o", str(folder / "media"), url])
    captions = sorted(folder.glob("media*.vtt"), key=lambda path: ("orig" not in path.name, path.name))
    if not captions:
        return None
    (folder / "transcript.txt").write_text("\n".join(vtt_to_lines(captions[0].read_text())) + "\n")
    info_file = folder / "media.info.json"
    return json.loads(info_file.read_text()) if info_file.exists() else {}


def from_whisper(source, folder, model_override=None):
    """Transcribe the audio locally. Returns the info dict (empty for a local file)."""
    need("ffmpeg")
    whisper = next(((command, model) for command, model in WHISPERS if shutil.which(command)), None)
    if not whisper:
        need("whisper")
    info = {}
    if source.startswith("http"):
        need("yt-dlp")
        run(["yt-dlp", "-x", "--write-info-json", *YTDLP_PACING, "-o", str(folder / "media.%(ext)s"), source])
        info_file = folder / "media.info.json"
        info = json.loads(info_file.read_text()) if info_file.exists() else {}
        media = next(path for path in folder.glob("media.*") if path.suffix not in (".json", ".vtt"))
    else:
        media = Path(source).expanduser().resolve()
        if not media.is_file():
            sys.exit(f"Not a file: {media}")
    audio = folder / "audio.wav"
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(media), "-vn", "-ac", "1", "-ar", "16000", str(audio)])
    command, model = whisper[0], model_override or whisper[1]
    print(f"Transcribing with {command} ({model}). An hour of audio takes about 2 to 30 minutes, "
          "depending on the computer.")
    run([command, str(audio), "--model", model, "--output_format" if command == "whisper" else "--output-format",
         "json", "--output_dir" if command == "whisper" else "--output-dir", str(folder)])
    segments = json.loads((folder / "audio.json").read_text())["segments"]
    lines = [f"[{stamp(segment['start'])}] {segment['text'].strip()}" for segment in segments]
    (folder / "transcript.txt").write_text("\n".join(lines) + "\n")
    audio.unlink()
    return info


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("source", help="YouTube or podcast URL, or a local audio or video file")
    parser.add_argument("--whisper", action="store_true", help="skip captions and transcribe the audio")
    parser.add_argument("--model", help="Whisper model, e.g. small for slow computers (default: turbo)")
    parser.add_argument("--out", help=f"work folder (default: {WORK_ROOT}/<name>)")
    args = parser.parse_args()
    folder = work_folder(args.source, args.out)
    info = None
    if args.source.startswith("http") and not args.whisper:
        need("yt-dlp")
        info = from_captions(args.source, folder)
        print("Used the video's own captions." if info is not None else "No captions found, using Whisper.")
    if info is None:
        info = from_whisper(args.source, folder, args.model)
    save_info(folder, info, args.source)
    print(f"Transcript: {folder / 'transcript.txt'}\nDetails:    {folder / 'info.json'}")


if __name__ == "__main__":
    main()
