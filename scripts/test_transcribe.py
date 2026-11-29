"""Run with: python3 -m unittest discover scripts"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from notes import problems, public_url
from transcribe import REPO, is_url, vtt_to_lines, whisper_command, work_folder

SCRIPTS = Path(__file__).resolve().parent

AUTO_CAPTIONS = """WEBVTT
Kind: captions
Language: en

00:00:01.000 --> 00:00:03.000 align:start position:0%
so<00:00:01.500><c> today</c>

00:00:03.000 --> 00:00:05.000
so today
we talk about offers

01:02:03.000 --> 01:02:04.000
the end
"""

PODCAST_CAPTIONS = """WEBVTT

STYLE
::cue { color: white }

NOTE made by hand

1
00:01.000 --> 00:02.000
Yeah.

2
00:05.000 --> 00:06.000
we make

3
00:06.000 --> 00:07.000
we make offers &gt; ads

4
10:00.000 --> 10:01.000
Yeah.
"""

# Fake tools: each writes what the real one would, so a whole run works offline.
FAKE_YTDLP = """#!/usr/bin/env python3
import json, sys, pathlib
out = sys.argv[sys.argv.index("-o") + 1]
info = {"title": "Fake Talk", "webpage_url": sys.argv[-1], "channel": "Fake", "duration": 75}
if "--skip-download" in sys.argv:
    pathlib.Path(out + ".info.json").write_text(json.dumps(info))
else:
    folder = pathlib.Path(out).parent
    (folder / "media.info.json").write_text(json.dumps(info))
    (folder / "media.m4a").write_text("audio")
"""
FAKE_FFMPEG = """#!/usr/bin/env python3
import sys, pathlib
pathlib.Path(sys.argv[-1]).write_text("wav")
"""
FAKE_WHISPER = """#!/usr/bin/env python3
import json, sys, pathlib
out = pathlib.Path(sys.argv[sys.argv.index("--output-dir") + 1])
(out / "audio.json").write_text(json.dumps({"segments": [{"start": 61, "text": " hello from whisper"}]}))
"""


class CaptionTest(unittest.TestCase):
    def test_youtube_rolling_captions_become_timed_lines_without_repeats(self):
        self.assertEqual(vtt_to_lines(AUTO_CAPTIONS),
                         ["[00:01] so today", "[00:03] we talk about offers", "[1:02:03] the end"])

    def test_times_without_hours_cue_numbers_and_repeats_later_on(self):
        self.assertEqual(vtt_to_lines(PODCAST_CAPTIONS),
                         ["[00:01] Yeah.", "[00:05] we make offers > ads", "[10:00] Yeah."])

    def test_captions_with_no_speech_give_nothing(self):
        self.assertEqual(vtt_to_lines("WEBVTT\nKind: captions\nLanguage: en\n"), [])


class InputTest(unittest.TestCase):
    def test_work_folder_inside_the_public_repo_is_refused_in_any_case(self):
        for folder in (REPO / "library" / "work", Path(str(REPO).upper()) / "work"):
            with self.assertRaises(SystemExit):
                work_folder("talk.mp3", str(folder))

    def test_work_folder_linked_into_the_repo_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            link = Path(tmp) / "link"
            link.symlink_to(REPO / "library")
            with self.assertRaises(SystemExit):
                work_folder("talk.mp3", str(link / "work"))

    def test_only_http_links_count_as_links(self):
        self.assertTrue(is_url("HTTPS://youtube.com/watch?v=x"))
        self.assertFalse(is_url("http-talk.mp3"))

    def test_private_link_parts_are_removed(self):
        self.assertEqual(public_url("https://me:pw@host.com/ep.mp3?token=SECRET&ep=3"), "https://host.com/ep.mp3?ep=3")
        self.assertEqual(public_url("https://www.youtube.com/watch?v=abc&t=90s"), "https://www.youtube.com/watch?v=abc&t=90s")

    def test_short_model_names_work_with_mlx(self):
        self.assertIn("mlx-community/whisper-small-mlx", whisper_command("mlx_whisper", "small", "a.wav", "out"))
        self.assertIn("small", whisper_command("whisper", "small", "a.wav", "out"))

    def test_pasted_transcript_lines_are_refused(self):
        note = "# Title\n\n[00:01] one\n[00:02] two\n[00:03] three\nsaved in /tmp/work/audio.wav\n"
        found = problems("Title.md", note)
        self.assertTrue(any("transcript lines" in problem for problem in found))
        self.assertIn("has a local file path", found)


class WholeRunTest(unittest.TestCase):
    """transcribe.py with fake yt-dlp, ffmpeg and mlx_whisper on PATH."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        tools = self.tmp / "bin"
        tools.mkdir()
        for name, code in (("yt-dlp", FAKE_YTDLP), ("ffmpeg", FAKE_FFMPEG), ("mlx_whisper", FAKE_WHISPER)):
            (tools / name).write_text(code)
            (tools / name).chmod(0o755)
        self.env = {**os.environ, "PATH": f"{tools}{os.pathsep}{os.path.dirname(sys.executable)}{os.pathsep}/usr/bin:/bin"}
        self.out = self.tmp / "work"

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def transcribe(self, url):
        return subprocess.run([sys.executable, str(SCRIPTS / "transcribe.py"), url, "--out", str(self.out)],
                              env=self.env, text=True, capture_output=True)

    def test_no_captions_falls_back_to_whisper_and_ignores_old_files(self):
        self.out.mkdir()
        (self.out / "media.en.vtt").write_text("WEBVTT\n\n00:00:01.000 --> 00:00:02.000\nold video words\n")
        result = self.transcribe("https://www.youtube.com/watch?v=new&token=SECRET")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual((self.out / "transcript.txt").read_text(), "[01:01] hello from whisper\n")
        info = json.loads((self.out / "info.json").read_text())
        self.assertEqual(info["source"], "https://www.youtube.com/watch?v=new")
        self.assertEqual(info["length"], "01:15")
        self.assertEqual(sorted(path.name for path in self.out.iterdir()), ["info.json", "media.en.vtt", "transcript.txt"])

    def test_empty_whisper_output_fails_and_keeps_the_last_transcript(self):
        (self.tmp / "bin" / "mlx_whisper").write_text(FAKE_WHISPER.replace(" hello from whisper", " "))
        self.out.mkdir()
        (self.out / "transcript.txt").write_text("[00:01] earlier run\n")
        result = self.transcribe("https://www.youtube.com/watch?v=silent")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("No speech", result.stderr)
        self.assertEqual((self.out / "transcript.txt").read_text(), "[00:01] earlier run\n")


if __name__ == "__main__":
    unittest.main()
