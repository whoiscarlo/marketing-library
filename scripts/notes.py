"""Read and clean library notes.

A note is a Markdown file with a small frontmatter block (one `key: value` per
line), a `# Title` heading and sections such as Summary, Takeaways, Lesson and
How to apply it. The library is public, so `clean_note` strips anything that
must not be published: transcripts, local file paths and Obsidian-only links.
"""
import re
from pathlib import Path

FRONTMATTER = re.compile(r"^---\n(.*?)\n---\n", re.S)
WIKILINK = re.compile(r"\[\[([^\]|#]+)(#[^\]|]*)?(?:\|([^\]]+))?\]\]")
GLOSSARY_TARGETS = {"glossary", "keywords"}
PRIVATE_SECTIONS = {"transcript"}
# Characters that break a clone on Windows or macOS.
BAD_FILENAME_CHARS = set('<>:"\\|?*')
FORMATS = ("video", "podcast", "audio", "book", "article", "course")


def split_frontmatter(text):
    """Return (list of (key, value) pairs, body). Missing frontmatter gives ([], text)."""
    match = FRONTMATTER.match(text)
    if not match:
        return [], text
    pairs = []
    for line in match.group(1).splitlines():
        key, separator, value = line.partition(":")
        if separator:
            pairs.append((key.strip(), value.strip()))
    return pairs, text[match.end():]


def join_frontmatter(pairs, body):
    if not pairs:
        return body
    lines = [f"{key}: {value}" for key, value in pairs]
    return "---\n" + "\n".join(lines) + "\n---\n" + body


def unquote(value):
    return value.strip().strip('"').strip("'")


def is_local_path(value):
    value = unquote(value)
    return value.startswith(("/", "~", "file:")) or "/Users/" in value


def metadata(text):
    """Frontmatter as a dict of plain strings, plus `title` from the heading if missing."""
    pairs, body = split_frontmatter(text)
    data = {key: unquote(value) for key, value in pairs}
    if not data.get("title"):
        heading = re.search(r"^# (.+)$", body, re.M)
        data["title"] = heading.group(1).strip() if heading else ""
    return data


def drop_private_sections(body):
    """Remove every `## Transcript` section, from its heading up to the next `## ` heading."""
    kept, skipping = [], False
    for line in body.splitlines(keepends=True):
        if line.startswith("## "):
            skipping = line[3:].strip().lower() in PRIVATE_SECTIONS
        if not skipping:
            kept.append(line)
    return "".join(kept).rstrip() + "\n"


def replace_wikilinks(body, glossary_link):
    """Glossary wikilinks become real links; any other wikilink becomes its plain text."""
    def replace(match):
        target, _anchor, alias = match.groups()
        label = alias or target
        if target.strip().lower() in GLOSSARY_TARGETS:
            return f"[{label}]({glossary_link})"
        return label
    return WIKILINK.sub(replace, body)


def clean_note(text, glossary_link):
    """Return the publishable version of a note. Safe to run on an already clean note."""
    pairs, body = split_frontmatter(text)
    public_pairs = [(key, value) for key, value in pairs
                    if not is_local_path(value) and "[[" not in value]
    body = replace_wikilinks(drop_private_sections(body), glossary_link)
    return join_frontmatter(public_pairs, body)


def problems(path, text):
    """Reasons a note cannot be published yet. Empty list means it is ready."""
    found = []
    data = metadata(text)
    if "TODO" in text:
        found.append("still has TODO")
    if "For Peek" in text:
        found.append('has a "For Peek" line: rewrite it as general advice under "How to apply it"')
    if "—" in text or "–" in text:
        found.append("has an em dash or en dash")
    if BAD_FILENAME_CHARS & set(Path(path).name):
        found.append(f'file name has one of {"".join(sorted(BAD_FILENAME_CHARS))}')
    if not data["title"]:
        found.append("has no # title")
    if data.get("format") not in FORMATS:
        found.append(f"format must be one of {', '.join(FORMATS)}")
    if not data.get("author"):
        found.append("has no author")
    return found
