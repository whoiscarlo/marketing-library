"""Run with: python3 -m unittest discover scripts"""
import unittest

from notes import clean_note, metadata, problems

RAW = """---
source: https://www.youtube.com/watch?v=abc
clip: "/Users/someone/videos/clip.mp4"
format: video
author: Alex Hormozi
related: "[[glossary]]"
---

# Why Do Ads Stop Working?

## Summary

Watch your [[glossary|CAC]] and [[keywords#Upsell|upsells]]. See [[Some Other Note]].

## How to apply it

Test one thing at a time.

## Transcript

> Machine transcript.

so today we're going to talk about
"""


class CleanNoteTest(unittest.TestCase):
    def setUp(self):
        self.cleaned = clean_note(RAW, "../../glossary.md")

    def test_drops_transcript_and_keeps_later_sections_order(self):
        self.assertNotIn("Transcript", self.cleaned)
        self.assertNotIn("today we're going", self.cleaned)
        self.assertIn("## How to apply it", self.cleaned)

    def test_drops_local_paths_and_wikilink_fields(self):
        self.assertNotIn("/Users/", self.cleaned)
        self.assertNotIn("related:", self.cleaned)
        self.assertIn("source: https://www.youtube.com/watch?v=abc", self.cleaned)

    def test_glossary_links_become_real_links(self):
        self.assertIn("[CAC](../../glossary.md)", self.cleaned)
        self.assertIn("[upsells](../../glossary.md)", self.cleaned)
        self.assertIn("See Some Other Note.", self.cleaned)
        self.assertNotIn("[[", self.cleaned)

    def test_cleaning_twice_changes_nothing(self):
        self.assertEqual(clean_note(self.cleaned, "../../glossary.md"), self.cleaned)

    def test_transcript_in_the_middle_keeps_the_section_after_it(self):
        text = "# T\n\n## Transcript\n\nwords\n\n## Lesson\n\nKeep me.\n"
        self.assertEqual(clean_note(text, "g.md"), "# T\n\n## Lesson\n\nKeep me.\n")


class ProblemsTest(unittest.TestCase):
    def test_clean_note_is_ready(self):
        self.assertEqual(problems("library/sales/Why Ads Stop.md", clean_note(RAW, "g.md")), [])

    def test_flags_todo_peek_dashes_filename_and_missing_fields(self):
        text = "---\nformat: blog\n---\n\n# T\n\nTODO\n\n**For Peek:** x — y\n"
        found = " | ".join(problems("library/sales/Why?.md", text))
        for expected in ("TODO", "For Peek", "dash", "file name", "format", "author"):
            self.assertIn(expected, found)

    def test_title_falls_back_to_heading(self):
        self.assertEqual(metadata("# Hello\n")["title"], "Hello")


if __name__ == "__main__":
    unittest.main()
