"""Read and clean library notes.

A note is a Markdown file with a small frontmatter block (one `key: value` per
line), a `# Title` heading and sections such as Summary, Takeaways, Lesson and
How to apply it. The library is public, so `clean_note` strips anything that
must not be published, and `problems` refuses a cleaned note if any of it is
still there. Removing is the convenience; refusing is the safety net.
"""
import re
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

FRONTMATTER = re.compile(r"^---\n(.*?)\n---\n", re.S)
KEY_LINE = re.compile(r"^([A-Za-z_][\w-]*):(.*)$")
# Only these frontmatter fields are published; every other field is dropped.
PUBLIC_FIELDS = ("title", "format", "author", "source", "length", "speakers", "compilation", "tags")
FORMATS = ("video", "podcast", "audio", "book", "article", "course")

HEADING = re.compile(r"^ {0,3}(#{1,6})\s+(.*?)\s*#*\s*$")
TRANSCRIPT_TITLE = re.compile(r"^(full |machine |video |raw )?transcript\b", re.I)
# A transcript runs to the end of the note unless one of these sections follows it.
NOTE_SECTIONS = {"summary", "takeaways", "lesson", "how to apply it", "chapters"}
MACHINE_MARKER = "Machine transcript"

EMBED = re.compile(r"!\[\[[^\]]*\]\]")
WIKILINK = re.compile(r"\[\[([^\]|#]*)(?:#([^\]|]*))?(?:\|([^\]]+))?\]\]")
GLOSSARY_TARGETS = {"glossary", "keywords"}

LOCAL_PATH = re.compile(r"/Users/|/home/|~/|(?<![\w.])/(?:tmp|private|var|Volumes)/|\b[A-Za-z]:[\\/]|\\\\[\w.-]+\\")
# Lines the way scripts/transcribe.py writes them: "[12:34] words".
TRANSCRIPT_LINE = re.compile(r"^\[\d+:\d{2}(?::\d{2})?\] ", re.M)
# Query fields that make a link private (signed podcast or file links).
SECRET_QUERY = re.compile(r"token|sig|signature|key|auth|expires|policy|credential|session|^x-amz-|^x-goog-", re.I)
PRIVATE_WORD = re.compile(r"\bpeek(able)?\b", re.I)
TODO = re.compile(r"\bTODO\b")
# Characters that break a clone on Windows or macOS.
BAD_FILENAME_CHARS = set('<>:"\\|?*')


def split_frontmatter(text):
    """Return (list of (key, value) pairs, body). A line that is not `key: value`
    is kept as part of the previous value, so nothing is lost on a rewrite."""
    match = FRONTMATTER.match(text)
    if not match:
        return [], text
    pairs = []
    for line in match.group(1).splitlines():
        key_line = KEY_LINE.match(line)
        if key_line:
            pairs.append((key_line.group(1), key_line.group(2).strip()))
        elif pairs:
            key, value = pairs[-1]
            pairs[-1] = (key, f"{value}\n{line}")
        else:
            pairs.append(("", line))
    return pairs, text[match.end():]


def join_frontmatter(pairs, body):
    if not pairs:
        return body
    lines = [(f"{key}: {value}" if value[:1] not in ("", "\n") else f"{key}:{value}") if key else value
             for key, value in pairs]
    return "---\n" + "\n".join(lines) + "\n---\n" + body


def unquote(value):
    return value.strip().strip('"').strip("'")


def metadata(text):
    """Frontmatter as a dict of plain strings, plus `title` from the heading if missing."""
    pairs, body = split_frontmatter(text)
    data = {key: unquote(value) for key, value in pairs if key}
    if not data.get("title"):
        heading = re.search(r"^# (.+)$", body, re.M)
        data["title"] = heading.group(1).strip() if heading else ""
    return data


def is_transcript_heading(line):
    heading = HEADING.match(line)
    return bool(heading and TRANSCRIPT_TITLE.match(heading.group(2).strip("*: ")))


def is_note_section(line):
    heading = HEADING.match(line)
    return bool(heading and heading.group(2).strip("*: ").lower() in NOTE_SECTIONS)


def drop_transcripts(body):
    """Remove every transcript section. Headings inside a transcript do not end it;
    only a known note section (Summary, Lesson and so on) or the end of the note does."""
    kept, skipping = [], False
    for line in body.splitlines(keepends=True):
        if is_transcript_heading(line):
            skipping = True
        elif skipping and is_note_section(line):
            skipping = False
        if not skipping:
            kept.append(line)
    return "".join(kept).rstrip() + "\n"


def replace_wikilinks(body, glossary_link):
    """Drop embeds; glossary wikilinks become real links; other wikilinks become plain text."""
    def replace(match):
        target, anchor, alias = (part.strip() if part else "" for part in match.groups())
        label = alias or anchor or target
        if target.lower() in GLOSSARY_TARGETS:
            return f"[{label if alias or anchor else 'glossary'}]({glossary_link})"
        return label
    return WIKILINK.sub(replace, EMBED.sub("", body))


def public_field(key, value):
    if key not in PUBLIC_FIELDS:
        return False
    return key != "source" or unquote(value).startswith("http")


def public_url(url):
    """The link without a login or private query fields (token=, signature=, ...)."""
    url = unquote(url)
    if not url:
        return url
    parts = urlsplit(url)
    host = parts.hostname or ""
    if parts.port:
        host = f"{host}:{parts.port}"
    query = [(name, value) for name, value in parse_qsl(parts.query, keep_blank_values=True)
             if not SECRET_QUERY.search(name)]
    return urlunsplit((parts.scheme, host, parts.path, urlencode(query), parts.fragment))


def clean_note(text, glossary_link):
    """Return the publishable version of a note. Running it twice changes nothing."""
    pairs, body = split_frontmatter(text)
    public_pairs = [(key, public_url(value) if key == "source" else value)
                    for key, value in pairs if public_field(key, value)]
    body = replace_wikilinks(drop_transcripts(body), glossary_link)
    return join_frontmatter(public_pairs, body)


def problems(path, text):
    """Reasons a note cannot be published. Pass the CLEANED text: this checks what
    will actually go public. Empty list means it is ready."""
    found = []
    pairs, body = split_frontmatter(text)
    data = metadata(text)
    if TODO.search(text):
        found.append("still has TODO")
    if PRIVATE_WORD.search(text):
        found.append('mentions Peek: rewrite it as general advice under "How to apply it"')
    if "—" in text or "–" in text:
        found.append("has an em dash or en dash")
    if any(is_transcript_heading(line) for line in body.splitlines()) or MACHINE_MARKER in text:
        found.append("still has a transcript")
    if len(TRANSCRIPT_LINE.findall(body)) >= 3:
        found.append("has [mm:ss] transcript lines: summarize them instead")
    if LOCAL_PATH.search(text):
        found.append("has a local file path")
    if "[[" in text:
        found.append("has an Obsidian [[link]] the cleaner could not convert")
    if any("\n" in value or not key for key, value in pairs):
        found.append("has a frontmatter value over several lines: write lists as tags: [a, b]")
    if BAD_FILENAME_CHARS & set(Path(path).name):
        found.append(f'file name has one of {"".join(sorted(BAD_FILENAME_CHARS))}')
    if not data["title"]:
        found.append("has no # title")
    return found


def note_problems(path, text):
    """Problems for a library note: the shared checks plus the fields indexes need."""
    found = problems(path, text)
    data = metadata(text)
    if data.get("format") not in FORMATS:
        found.append(f"format must be one of {', '.join(FORMATS)}")
    if not data.get("author"):
        found.append("has no author")
    return found
