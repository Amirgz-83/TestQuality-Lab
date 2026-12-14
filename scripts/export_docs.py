"""Export committed research documentation and its SHA-256 checksum."""
from __future__ import annotations

import argparse
import hashlib
import io
import logging
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ROOT_FILES = ("README.md", "CHECKLIST.md", "PROJECT_STATUS.md", "CHANGELOG.md", "CITATION.cff")
DOC_SUFFIXES = {".md", ".rst", ".txt", ".pdf", ".png", ".jpg", ".jpeg", ".svg", ".csv", ".json"}


def git(root: Path, *args: str) -> bytes:
    return subprocess.check_output(["git", *args], cwd=root)


def revision(root: Path, ref: str) -> str:
    return git(root, "rev-parse", "--verify", ref).decode().strip()


def check_clean(root: Path) -> None:
    if git(root, "status", "--porcelain"):
        raise ValueError("Working tree is not clean; commit or review changes first.")


def documentation_paths(root: Path, commit: str) -> list[str]:
    entries = git(root, "ls-tree", "-r", "-z", commit).split(b"\0")
    selected = []
    for entry in entries:
        if not entry:
            continue
        metadata, raw_name = entry.split(b"\t", 1)
        mode, kind, _ = metadata.split()
        name = raw_name.decode("utf-8")
        if name not in ROOT_FILES and not (name.startswith("docs/") and Path(name).suffix.lower() in DOC_SUFFIXES):
            continue
        if kind != b"blob" or mode not in (b"100644", b"100755"):
            raise ValueError(f"Non-regular documentation entry: {name}")
        if "\\" in name or any(p in ("", ".", "..") for p in name.split("/")):
            raise ValueError(f"Unsafe archive path: {name}")
        selected.append(name)
    missing = set(ROOT_FILES) - set(selected)
    if missing:
        raise ValueError(f"Required documents missing: {', '.join(sorted(missing))}")
    if not any(p.startswith("docs/") for p in selected):
        raise ValueError("No tracked research documents found in docs/.")
    return sorted(selected)


def archive_bytes(root: Path, commit: str, paths: list[str]) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        archive.comment = commit.encode("ascii")
        for name in paths:
            info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, git(root, "show", f"{commit}:{name}"), compresslevel=9)
    return buffer.getvalue()


def write_once(path: Path, data: bytes) -> None:
    if path.exists():
        if not path.is_file() or path.read_bytes() != data:
            raise FileExistsError(f"Refusing to replace a different existing file: {path}")
        return
    try:
        with path.open("xb") as stream:
            stream.write(data)
    except OSError:
        # A failed write must not be reported as successful.
        raise


def export(root: Path, output: Path) -> tuple[Path, str, str]:
    root, output = root.resolve(), output.resolve()
    if output == root or root in output.parents:
        raise ValueError("Output directory must be outside the repository.")
    check_clean(root)
    if git(root, "branch", "--show-current").decode().strip() != "main":
        raise ValueError("Expected branch main.")
    commit = revision(root, "HEAD")
    git(root, "fetch", "--no-tags", "origin", "refs/heads/main")
    if commit != revision(root, "FETCH_HEAD"):
        raise ValueError("Local HEAD differs from origin/main; no archive created.")
    paths = documentation_paths(root, commit)
    data = archive_bytes(root, commit, paths)
    check_clean(root)
    if revision(root, "HEAD") != commit:
        raise ValueError("HEAD changed during export.")
    digest = hashlib.sha256(data).hexdigest()
    output.mkdir(parents=True, exist_ok=True)
    archive = output / f"TestQuality-Lab-Docs-{commit[:7]}.zip"
    sidecar = archive.with_suffix(".zip.sha256")
    checksum = f"{digest}  {archive.name}\n".encode("ascii")
    # Check both destinations before writing either one.
    for path, contents in ((archive, data), (sidecar, checksum)):
        if path.exists() and (not path.is_file() or path.read_bytes() != contents):
            raise FileExistsError(f"Refusing to replace a different existing file: {path}")
    write_once(archive, data)
    write_once(sidecar, checksum)
    logging.info("GitHub/remote synchronization: VERIFIED at fetch")
    logging.info("Commit: %s", commit)
    logging.info("Archive: %s", archive)
    logging.info("SHA256: %s", digest)
    logging.info("Size: %d bytes; files: %d", len(data), len(paths))
    return archive, digest, commit


def verify_copy(local: Path, downloaded: Path) -> str:
    local, downloaded = local.resolve(), downloaded.resolve()
    if local == downloaded or not local.is_file() or not downloaded.is_file():
        raise ValueError("Select two different existing files (local archive and downloaded copy).")
    if local.samefile(downloaded):
        raise ValueError("The two paths refer to the same file.")
    with local.open("rb") as stream:
        expected = hashlib.file_digest(stream, "sha256").hexdigest()
    with downloaded.open("rb") as stream:
        actual = hashlib.file_digest(stream, "sha256").hexdigest()
    if actual != expected:
        raise ValueError(f"Archive checksum mismatch: local={expected}, downloaded={actual}")
    return actual


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT.parent / "TestQuality-Lab-Exports")
    parser.add_argument("--verify-copy", nargs=2, type=Path, metavar=("LOCAL_ZIP", "DOWNLOADED_ZIP"))
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(message)s", stream=sys.stdout)
    try:
        if args.verify_copy:
            digest = verify_copy(*args.verify_copy)
            logging.info("SHA256: %s", digest)
            logging.info("DOWNLOADED COPY VERIFICATION: PASSED")
        else:
            export(ROOT, args.output)
            logging.info("DOCUMENTATION EXPORT: PASSED")
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        logging.error("FAILED: %s", exc)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
