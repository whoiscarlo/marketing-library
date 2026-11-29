"""End-to-end publish runs against a throwaway git remote.

Run with: python3 -m unittest discover scripts
"""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
NOTE = "---\nformat: video\nauthor: Alex Hormozi\n---\n\n# Why Ads Stop\n\n## Lesson\n\nTest one thing.\n"


def run(*command, cwd, check=True):
    result = subprocess.run(command, cwd=cwd, text=True, capture_output=True)
    if check and result.returncode != 0:
        raise AssertionError(f"{command} failed:\n{result.stdout}{result.stderr}")
    return result


class PublishTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.remote = self.tmp / "remote.git"
        self.repo = self.tmp / "repo"
        run("git", "init", "-q", "--bare", "-b", "main", str(self.remote), cwd=self.tmp)
        run("git", "init", "-q", "-b", "main", str(self.repo), cwd=self.tmp)
        for setting in (("user.name", "Test"), ("user.email", "test@example.com")):
            run("git", "config", *setting, cwd=self.repo)
        run("git", "remote", "add", "origin", str(self.remote), cwd=self.repo)
        shutil.copytree(SCRIPTS, self.repo / "scripts", ignore=shutil.ignore_patterns("__pycache__", "test_*"))
        (self.repo / "library" / "sales").mkdir(parents=True)
        (self.repo / "glossary.md").write_text("# Glossary\n")
        shutil.copy(SCRIPTS.parent / ".gitignore", self.repo / ".gitignore")
        run("git", "add", "-A", cwd=self.repo)
        run("git", "commit", "-q", "-m", "start", cwd=self.repo)
        run("git", "push", "-q", "-u", "origin", "main", cwd=self.repo)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def publish(self):
        return run(sys.executable, "scripts/library.py", "publish", cwd=self.repo, check=False)

    def remote_files(self):
        if run("git", "rev-parse", "--verify", "-q", "main", cwd=self.remote, check=False).returncode:
            return []
        return run("git", "ls-tree", "-r", "--name-only", "main", cwd=self.remote).stdout.splitlines()

    def add_note(self, body=NOTE):
        (self.repo / "library" / "sales" / "Why Ads Stop.md").write_text(body)

    def test_publishes_a_note_and_strips_its_transcript(self):
        self.add_note(NOTE + "\n## Transcript\n\nsecret words\n")
        result = self.publish()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("library/sales/Why Ads Stop.md", self.remote_files())
        pushed = run("git", "show", "main:library/sales/Why Ads Stop.md", cwd=self.remote).stdout
        self.assertNotIn("secret", pushed)

    def test_stray_work_file_blocks_the_publish(self):
        self.add_note()
        (self.repo / "draft notes.md").write_text("secret words")
        result = self.publish()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("draft notes.md", result.stderr)
        self.assertNotIn("library/sales/Why Ads Stop.md", self.remote_files())

    def test_committed_code_change_is_not_pushed(self):
        (self.repo / "scripts" / "extra.py").write_text("print('unreviewed')\n")
        run("git", "add", "-A", cwd=self.repo)
        run("git", "commit", "-q", "-m", "code", cwd=self.repo)
        self.add_note()
        result = self.publish()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("scripts/extra.py", result.stderr)
        self.assertNotIn("scripts/extra.py", self.remote_files())

    def test_refuses_off_main(self):
        run("git", "switch", "-q", "-c", "draft", cwd=self.repo)
        self.add_note()
        result = self.publish()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("only on main", result.stderr)

    def test_failed_push_is_retried_on_the_next_run(self):
        self.add_note()
        hidden = self.tmp / "remote-away.git"
        self.remote.rename(hidden)
        self.assertNotEqual(self.publish().returncode, 0)
        hidden.rename(self.remote)
        result = self.publish()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("Pushed", result.stdout)
        self.assertIn("library/sales/Why Ads Stop.md", self.remote_files())

    def test_second_run_has_nothing_to_publish(self):
        self.add_note()
        self.assertEqual(self.publish().returncode, 0)
        self.assertIn("Nothing to publish", self.publish().stdout)


if __name__ == "__main__":
    unittest.main()
