"""Run with: python3 -m unittest discover scripts"""
import unittest

from transcribe import REPO, vtt_to_lines, work_folder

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


class TranscribeTest(unittest.TestCase):
    def test_captions_become_timed_lines_without_repeats(self):
        self.assertEqual(vtt_to_lines(AUTO_CAPTIONS),
                         ["[00:01] so today", "[00:03] we talk about offers", "[1:02:03] the end"])

    def test_work_folder_inside_the_public_repo_is_refused(self):
        with self.assertRaises(SystemExit):
            work_folder("talk.mp3", str(REPO / "library" / "work"))


if __name__ == "__main__":
    unittest.main()
