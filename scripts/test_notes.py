"""Run with: python3 -m unittest discover scripts"""
import unittest

from notes import clean_note, metadata, note_problems

HEAD = "---\nformat: video\nauthor: Alex Hormozi\n---\n\n# T\n\n"
RAW = """---
source: https://www.youtube.com/watch?v=abc
clip: "/Users/someone/videos/clip.mp4"
video: clips/relative.mp4
format: video
author: Alex Hormozi
related: "[[glossary]]"
---

# Why Do Ads Stop Working?

## Summary

Watch your [[glossary|CAC]] and [[keywords#Upsell|upsells]]. See [[Some Other Note]] and [[glossary#LTV]].
![[private-client-screenshot.png]]

## How to apply it

Test one thing at a time.

## Transcript

> Machine transcript.

so today we're going to talk about
"""


def cleaned(body):
    return clean_note(HEAD + body, "g.md")


class CleanNoteTest(unittest.TestCase):
    def setUp(self):
        self.cleaned = clean_note(RAW, "../../glossary.md")

    def test_drops_transcript_and_keeps_earlier_sections(self):
        self.assertNotIn("Transcript", self.cleaned)
        self.assertNotIn("today we're going", self.cleaned)
        self.assertIn("## How to apply it", self.cleaned)

    def test_keeps_only_public_fields(self):
        self.assertNotIn("/Users/", self.cleaned)
        self.assertNotIn("relative.mp4", self.cleaned)
        self.assertNotIn("related:", self.cleaned)
        self.assertIn("source: https://www.youtube.com/watch?v=abc", self.cleaned)

    def test_local_source_is_dropped(self):
        self.assertNotIn("source:", clean_note("---\nsource: Videos/a.mp4\n---\n# T\n", "g.md"))

    def test_links(self):
        self.assertIn("[CAC](../../glossary.md)", self.cleaned)
        self.assertIn("[upsells](../../glossary.md)", self.cleaned)
        self.assertIn("[LTV](../../glossary.md)", self.cleaned)
        self.assertIn("See Some Other Note", self.cleaned)
        self.assertNotIn("private-client", self.cleaned)
        self.assertNotIn("[[", self.cleaned)

    def test_cleaning_twice_changes_nothing(self):
        self.assertEqual(clean_note(self.cleaned, "../../glossary.md"), self.cleaned)

    def test_any_transcript_heading_is_removed(self):
        for heading in ("### Transcript", "## Full transcript", "# Transcript:", "  ## Transcript ##",
                        "## **Transcript**"):
            with self.subTest(heading=heading):
                self.assertNotIn("secret", cleaned(f"{heading}\n\nsecret words\n"))

    def test_heading_inside_transcript_does_not_end_it(self):
        self.assertNotIn("secret", cleaned("## Transcript\n\nhello\n## Q and A\nsecret words\n"))

    def test_note_section_after_transcript_is_kept(self):
        self.assertTrue(cleaned("## Transcript\n\nwords\n\n## Lesson\n\nKeep me.\n").endswith("## Lesson\n\nKeep me.\n"))

    def test_multiline_frontmatter_survives_a_rewrite(self):
        text = "---\ntags:\n  - ads\n  - hooks\n---\n# T\n"
        self.assertEqual(clean_note(text, "g.md"), text)


class ProblemsTest(unittest.TestCase):
    def test_clean_note_is_ready(self):
        self.assertEqual(note_problems("library/sales/Why Ads Stop.md", clean_note(RAW, "g.md")), [])

    def test_flags_everything_that_must_not_go_public(self):
        text = ("---\nformat: blog\ntags:\n  - a\n---\n\n# T\n\nTODO\n\n**For peek:** x \u2014 y\n"
                "> Machine transcript\nSaved in /Users/me/notes and C:\\Users\\me and [[#plan]]\n")
        found = " | ".join(note_problems("library/sales/Why?.md", text))
        for expected in ("TODO", "Peek", "dash", "transcript", "local file path", "[[link]]",
                         "several lines", "file name", "format", "author"):
            self.assertIn(expected, found)

    def test_template_comment_in_format_is_refused(self):
        found = note_problems("a.md", "---\nformat: video   # video, podcast\nauthor: A\n---\n# T\n")
        self.assertTrue(any("format" in problem for problem in found))

    def test_title_falls_back_to_heading(self):
        self.assertEqual(metadata("# Hello\n")["title"], "Hello")


if __name__ == "__main__":
    unittest.main()
