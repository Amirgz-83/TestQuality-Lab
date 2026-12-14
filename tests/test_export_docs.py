"""Integration checks using disposable local Git repositories."""
import hashlib
import importlib.util
import subprocess
import tempfile
import unittest
import zipfile
from pathlib import Path

spec = importlib.util.spec_from_file_location("export_docs", Path(__file__).resolve().parents[1] / "scripts" / "export_docs.py")
exporter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(exporter)


class DocumentationExportTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.root = self.base / "repo"
        self.root.mkdir()
        self.out = self.base / "out"
        self.remote = self.base / "remote.git"
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.name", "Export fixture")
        self.git("config", "user.email", "fixture@example.invalid")
        self.git("config", "commit.gpgsign", "false")
        self.git("config", "core.autocrlf", "false")
        for name in exporter.ROOT_FILES:
            (self.root / name).write_bytes(b"document\n")
        (self.root / "docs").mkdir()
        (self.root / "docs" / "study.md").write_bytes(b"research\n")
        (self.root / "source.py").write_bytes(b"pass\n")
        self.git("add", ".")
        self.git("commit", "-qm", "fixture")
        self.git("init", "-q", "--bare", str(self.remote))
        self.git("remote", "add", "origin", str(self.remote))
        self.git("push", "-q", "-u", "origin", "main")

    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.root, stderr=subprocess.PIPE)

    def test_archive_contents_and_checksum(self):
        path, digest, commit = exporter.export(self.root, self.out)
        with zipfile.ZipFile(path) as archive:
            self.assertEqual(set(archive.namelist()), set(exporter.ROOT_FILES) | {"docs/study.md"})
            self.assertEqual(archive.read("docs/study.md"), b"research\n")
            self.assertEqual(archive.comment.decode(), commit)
        self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), digest)
        self.assertEqual(path.with_suffix(".zip.sha256").read_text().split()[0], digest)

    def test_repeat_export_is_identical(self):
        self.assertEqual(exporter.export(self.root, self.out), exporter.export(self.root, self.out))

    def test_dirty_tree_rejected(self):
        (self.root / "README.md").write_text("uncommitted")
        with self.assertRaises(ValueError):
            exporter.export(self.root, self.out)
        self.assertFalse(self.out.exists())

    def test_unpushed_commit_rejected(self):
        self.git("commit", "--allow-empty", "-qm", "unpushed")
        with self.assertRaises(ValueError):
            exporter.export(self.root, self.out)
        self.assertFalse(self.out.exists())

    def test_conflicting_archive_not_overwritten(self):
        archive, _, _ = exporter.export(self.root, self.out)
        archive.write_bytes(b"existing")
        with self.assertRaises(FileExistsError):
            exporter.export(self.root, self.out)
        self.assertEqual(archive.read_bytes(), b"existing")

    def test_downloaded_copy_verification(self):
        archive, digest, _ = exporter.export(self.root, self.out)
        copy = self.base / "download.zip"
        copy.write_bytes(archive.read_bytes())
        self.assertEqual(exporter.verify_copy(archive, copy), digest)
        with self.assertRaises(ValueError):
            exporter.verify_copy(archive, archive)
        copy.write_bytes(b"different")
        with self.assertRaises(ValueError):
            exporter.verify_copy(archive, copy)


if __name__ == "__main__":
    unittest.main()
