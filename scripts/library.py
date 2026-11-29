"""Clean, index and publish the marketing library.

    python3 scripts/library.py check     list notes that are not ready to publish
    python3 scripts/library.py index     clean every note and rebuild the index pages
    python3 scripts/library.py publish   check, clean, index, commit and push to GitHub
"""
import argparse
import subprocess
import sys
from collections import defaultdict
from pathlib import Path
from urllib.parse import quote

from notes import clean_note, metadata, problems

ROOT = Path(__file__).resolve().parent.parent
LIBRARY = ROOT / "library"
GENERATED = {"README.md"}

THEMES = {
    "offers-and-pricing": ("Offers and Pricing", "What to sell, what to charge, free offers, upsells, guarantees and money models."),
    "sales": ("Sales", "Closing, negotiation, sales calls, enterprise deals and sales teams."),
    "ads-and-lead-gen": ("Ads and Lead Generation", "Paid ads, funnels, cold outreach, referrals, affiliates and getting leads."),
    "content-and-social": ("Content and Social", "Organic content, social media, email newsletters and giving value before selling."),
    "copywriting": ("Copywriting", "Headlines, sales letters, VSLs, landing pages and writing that sells."),
    "brand-and-positioning": ("Brand and Positioning", "Brand voice, naming, story, proof, trust and standing out."),
    "product-growth": ("Product Growth", "How apps and games keep users, price, and make money, learned by taking them apart."),
    "scaling-and-ops": ("Scaling and Operations", "Growing revenue and margin, unit economics, hiring, delegation and systems."),
    "mindset": ("Mindset", "Focus, consistency, goals and the habits behind the work."),
}
FORMAT_TITLES = {"video": "Videos", "podcast": "Podcasts", "audio": "Audio", "book": "Books",
                 "article": "Articles", "course": "Courses"}


def notes_in(folder):
    return sorted((path for path in folder.rglob("*.md") if path.name not in GENERATED),
                  key=lambda path: path.as_posix().lower())


def all_notes():
    return notes_in(LIBRARY) if LIBRARY.is_dir() else []


def glossary_link(path):
    depth = len(path.parent.relative_to(ROOT).parts)
    return "../" * depth + "glossary.md"


def link(from_dir, path):
    return quote(path.relative_to(from_dir).as_posix(), safe="/")


def note_line(from_dir, path):
    data = metadata(path.read_text(errors="replace"))
    line = f"- [{data['title']}]({link(from_dir, path)})"
    details = [part for part in (data.get("author"), data.get("length")) if part]
    if details:
        line += f" ({', '.join(details)})"
    if data.get("source", "").startswith("http"):
        line += f" · [source]({data['source']})"
    return line


def theme_readme(slug, folder):
    title, description = THEMES[slug]
    lines = [f"# {title}", "", description, "", "[Back to the library](../../README.md)", ""]
    by_subfolder = defaultdict(list)
    for path in notes_in(folder):
        by_subfolder[path.parent].append(path)
    for subfolder in sorted(by_subfolder, key=lambda item: (item != folder, item.as_posix())):
        if subfolder != folder:
            lines += [f"## {subfolder.name.replace('-', ' ').capitalize()}", ""]
        lines += [note_line(folder, path) for path in by_subfolder[subfolder]] + [""]
    return "\n".join(lines)


def grouped_page(title, intro, key, order=None):
    groups = defaultdict(list)
    for path in all_notes():
        groups[metadata(path.read_text(errors="replace")).get(key) or "Unknown"].append(path)
    names = order or sorted(groups, key=lambda name: (-len(groups[name]), name))
    lines = [f"# {title}", "", intro, "", "[Back to the library](README.md)", ""]
    for name in names:
        if groups.get(name):
            lines += [f"## {FORMAT_TITLES.get(name, name)} ({len(groups[name])})", ""]
            lines += [note_line(ROOT, path) for path in groups[name]] + [""]
    return "\n".join(lines)


def root_readme(theme_dirs):
    total = len(all_notes())
    lines = [
        "# Marketing Library",
        "",
        f"Summaries of the marketing and sales videos, books, articles and audio we study: {total} notes in {len(theme_dirs)} themes.",
        "Each note has a summary, the key takeaways, the one lesson, and how to apply it, with a link to the original where there is one.",
        "",
        "- Browse by [format](by-format.md) (videos, books, articles, audio) or by [author](by-author.md).",
        "- Look up terms like CAC, LTV and AOV in the [glossary](glossary.md).",
        "- Add new content with the skills in [skills/](skills/).",
        "",
        "## Themes",
        "",
    ]
    for slug, folder in theme_dirs.items():
        title, description = THEMES[slug]
        lines.append(f"- [{title}](library/{slug}/README.md) ({len(notes_in(folder))}): {description}")
    lines += [
        "",
        "## Adding to the library",
        "",
        "Two Claude Code skills live in [skills/](skills/):",
        "",
        "- [summarize-content](skills/summarize-content/SKILL.md) turns a video, podcast, article or book into a note.",
        "- [publish-to-library](skills/publish-to-library/SKILL.md) checks the notes, rebuilds these index pages, commits and pushes.",
        "",
        "To use them, link each folder into `~/.claude/skills/`:",
        "",
        "```sh",
        'ln -s "$PWD/skills/summarize-content" ~/.claude/skills/summarize-content',
        'ln -s "$PWD/skills/publish-to-library" ~/.claude/skills/publish-to-library',
        "```",
        "",
        "Notes are summaries in our own words with a link to the original. Transcripts and full texts are never stored here.",
    ]
    return "\n".join(lines + [""])


def clean_all():
    for path in [*all_notes(), ROOT / "glossary.md"]:
        text = path.read_text(errors="replace")
        cleaned = clean_note(text, glossary_link(path))
        if cleaned != text:
            path.write_text(cleaned)


def build_index():
    unknown = sorted(path.name for path in LIBRARY.iterdir() if path.is_dir() and path.name not in THEMES)
    if unknown:
        sys.exit(f"Theme folders missing from THEMES in scripts/library.py: {unknown}")
    theme_dirs = {slug: LIBRARY / slug for slug in THEMES if (LIBRARY / slug).is_dir()}
    for slug, folder in theme_dirs.items():
        (folder / "README.md").write_text(theme_readme(slug, folder))
    (ROOT / "README.md").write_text(root_readme(theme_dirs))
    (ROOT / "by-format.md").write_text(grouped_page(
        "By format", "Every note, grouped by what kind of content it came from.", "format", list(FORMAT_TITLES)))
    (ROOT / "by-author.md").write_text(grouped_page(
        "By author", "Every note, grouped by who made the original.", "author"))
    print(f"Indexed {len(all_notes())} notes in {len(theme_dirs)} themes")


def report_problems():
    """Print every note that is not ready. Returns True when all notes are ready."""
    bad = {path: found for path in all_notes() if (found := problems(path, path.read_text(errors="replace")))}
    for path, found in bad.items():
        print(f"{path.relative_to(ROOT)}: {'; '.join(found)}")
    return not bad


def git(*arguments, capture=False):
    result = subprocess.run(["git", "-C", str(ROOT), *arguments], check=True, text=True, capture_output=capture)
    return result.stdout if capture else ""


def changed_notes():
    status = git("status", "--porcelain", "--untracked-files=all", capture=True)
    paths = [line[3:].strip().strip('"') for line in status.splitlines()]
    return [path for path in paths if path.startswith("library/") and path.endswith(".md")
            and Path(path).name not in GENERATED]


def publish(message):
    clean_all()
    if not report_problems():
        sys.exit("Fix the notes above, then publish again.")
    build_index()
    notes = changed_notes()
    git("add", "-A")
    if not git("status", "--porcelain", capture=True).strip():
        print("Nothing to publish: the repo already matches GitHub.")
        return
    titles = [Path(path).stem for path in notes]
    subject = message or (f"docs: add {titles[0]}" if len(titles) == 1 else f"docs: add {len(titles)} notes")
    body = "\n".join(f"- {path}" for path in notes) or "- index update"
    git("commit", "-q", "-m", f"{subject}\n\n{body}")
    git("pull", "-q", "--rebase")
    git("push", "-q")
    print(f"Published {len(notes)} note(s): {git('log', '--oneline', '-1', capture=True).strip()}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=["check", "index", "publish"])
    parser.add_argument("--message", help="commit subject for publish; default names the new notes")
    args = parser.parse_args()
    if args.command == "check":
        sys.exit(0 if report_problems() else 1)
    if args.command == "index":
        clean_all()
        build_index()
    else:
        publish(args.message)


if __name__ == "__main__":
    main()
