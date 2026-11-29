"""Publish the library: pull, clean, check, index, commit and push to origin main.

Run through `python3 scripts/library.py publish`. It refuses to run off `main`,
refuses when anything other than notes has changed, and pushes any commit an
earlier run left behind, so a failed push is retried instead of forgotten.
"""
import subprocess
import sys
from pathlib import Path

from library import GENERATED, ROOT, build_index, clean_all, report_problems

BRANCH = "main"
REMOTE = "origin"
INDEX_PAGES = ("README.md", "by-format.md", "by-author.md")
VERBS = {"A": "add", "M": "update", "D": "remove", "R": "rename"}


def git(*arguments):
    """Run git in the repo. On failure, stop with git's own message."""
    result = subprocess.run(["git", "-C", str(ROOT), *arguments], text=True, capture_output=True)
    if result.returncode != 0:
        sys.exit(f"git {' '.join(arguments)} failed, nothing more was done:\n{result.stderr.strip()}")
    return result.stdout


def is_publishable_path(path):
    """Notes, the glossary and the generated index pages. Everything else is code or a stray file."""
    parts = Path(path).parts
    if path in ("glossary.md", *INDEX_PAGES):
        return True
    return len(parts) > 1 and parts[0] == "library" and path.endswith(".md")


def changed_paths():
    """Every changed, deleted or untracked path in the working tree (renames give both names)."""
    entries = git("status", "--porcelain", "-z", "--untracked-files=all").split("\0")
    paths, index = [], 0
    while index < len(entries):
        entry = entries[index]
        if entry:
            paths.append(entry[3:])
            if entry[0] == "R":
                index += 1
                paths.append(entries[index])
        index += 1
    return paths


def remote_branch_exists():
    git("fetch", "-q", REMOTE)
    result = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--verify", "-q", f"{REMOTE}/{BRANCH}"],
                            capture_output=True)
    return result.returncode == 0


def commits_to_push(remote_exists):
    if not remote_exists:
        return int(git("rev-list", "--count", "HEAD").strip())
    return int(git("rev-list", "--count", f"{REMOTE}/{BRANCH}..HEAD").strip())


def unpushed_strays(remote_exists):
    """Files that are not notes, in commits GitHub does not have yet."""
    log = git("log", "--format=", "--name-only", "-z", f"{REMOTE}/{BRANCH}..HEAD" if remote_exists else "HEAD")
    return sorted({path.strip() for path in log.split("\0") if path.strip() and not is_publishable_path(path.strip())})


def staged_notes():
    """(verb, path) for each staged note, ignoring generated index pages."""
    entries = [entry for entry in git("diff", "--cached", "--name-status", "-z").split("\0") if entry]
    changes, index = [], 0
    while index < len(entries):
        status = entries[index][0]
        path = entries[index + (2 if status in "RC" else 1)]
        index += 3 if status in "RC" else 2
        if path.startswith("library/") and Path(path).name not in GENERATED:
            changes.append((VERBS.get(status, "update"), path))
    return changes


def commit_message(subject, changes):
    if not subject:
        verbs = sorted({verb for verb, _ in changes})
        if len(changes) == 1:
            subject = f"docs: {changes[0][0]} {Path(changes[0][1]).stem}"
        else:
            subject = f"docs: {' and '.join(verbs) or 'update'} {len(changes) or 'index'} notes"
    body = "\n".join(f"- {verb} {path}" for verb, path in changes) or "- index update"
    return f"{subject}\n\n{body}"


def refuse_unsafe_start():
    branch = git("rev-parse", "--abbrev-ref", "HEAD").strip()
    if branch != BRANCH:
        sys.exit(f"Publish runs only on {BRANCH}; this checkout is on {branch}. Run: git switch {BRANCH}")
    strays = sorted({path for path in changed_paths() if not is_publishable_path(path)})
    if strays:
        sys.exit("These changed files are not notes, so publish will not push them:\n  "
                 + "\n  ".join(strays)
                 + "\nMove work files (transcripts, PDFs, videos) out of the repo. "
                   "Commit code changes on a branch and get them reviewed first.")


def publish(subject=None):
    refuse_unsafe_start()
    remote_exists = remote_branch_exists()
    if remote_exists:
        git("pull", "-q", "--rebase", "--autostash", REMOTE, BRANCH)
    clean_all()
    if not report_problems():
        sys.exit("Fix the files above, then publish again. Nothing was committed or pushed.")
    build_index()
    pages = [page for page in ("library", "glossary.md", *INDEX_PAGES) if (ROOT / page).exists()]
    git("add", "-A", "--", *pages)
    changes = staged_notes()
    if git("diff", "--cached", "--name-only").strip():
        git("commit", "-q", "-m", commit_message(subject, changes))
    pending = commits_to_push(remote_exists)
    strays = unpushed_strays(remote_exists)
    if strays:
        sys.exit("Commits waiting to go to GitHub change files that are not notes, so publish "
                 "will not push them:\n  " + "\n  ".join(strays)
                 + "\nCode goes through a reviewed branch. Nothing was pushed.")
    if not pending:
        print("Nothing to publish: GitHub already has every note.")
        return
    git("push", "-q", "-u", REMOTE, BRANCH)
    print(f"Pushed {pending} commit(s) to {REMOTE}/{BRANCH}: {git('log', '--oneline', '-1').strip()}")
