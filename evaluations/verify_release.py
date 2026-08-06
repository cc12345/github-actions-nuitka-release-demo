#!/usr/bin/env python3
"""Verify a published GitHub Release created by this demonstration project.

The evaluator uses the authenticated GitHub CLI to download the named release,
checks that its x64 and ARM64 archives plus SHA-256 files are present, validates
the checksums, and inspects each archive's executable with the host `file`
command. It does not attempt to execute Linux binaries on a macOS host; native
execution is already a required CI build-job check.

Example:
    python evaluations/verify_release.py --repo cc12345/github-actions-nuitka-release-demo --tag v1.0.0
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import tarfile
import tempfile
from pathlib import Path


def sha256(path: Path) -> str:
    """Calculate an asset digest incrementally."""
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def expected_names(tag: str) -> set[str]:
    """Return the four Linux release asset names required for one tag."""
    archives = {
        f"hello-nuitka-linux-x64-{tag}.tar.gz",
        f"hello-nuitka-linux-arm64-{tag}.tar.gz",
    }
    return archives | {f"{name}.sha256" for name in archives}


def run(command: list[str], **kwargs: object) -> subprocess.CompletedProcess[str]:
    """Run a verification command and retain useful diagnostics on failure."""
    print("+", " ".join(command), flush=True)
    return subprocess.run(command, check=True, text=True, **kwargs)


def verify(repo: str, tag: str) -> None:
    """Download and structurally validate the exact release identified by tag."""
    if shutil.which("gh") is None:
        raise RuntimeError("GitHub CLI (gh) is required for release verification")

    release = run(
        ["gh", "release", "view", tag, "--repo", repo, "--json", "assets,url"],
        capture_output=True,
    )
    metadata = json.loads(release.stdout)
    asset_names = {asset["name"] for asset in metadata["assets"]}
    missing = expected_names(tag) - asset_names
    if missing:
        raise RuntimeError(f"Release is missing expected assets: {sorted(missing)}")

    with tempfile.TemporaryDirectory(prefix="nuitka-release-verify-") as temporary:
        directory = Path(temporary)
        run(["gh", "release", "download", tag, "--repo", repo, "--dir", str(directory)])
        for archive_name in sorted(name for name in expected_names(tag) if name.endswith(".tar.gz")):
            archive = directory / archive_name
            checksum_file = directory / f"{archive_name}.sha256"
            expected_digest, expected_file = checksum_file.read_text(encoding="utf-8").strip().split(maxsplit=1)
            if expected_file != archive_name or sha256(archive) != expected_digest:
                raise RuntimeError(f"Checksum validation failed for {archive_name}")
            with tarfile.open(archive, "r:gz") as tar:
                members = [member for member in tar.getmembers() if member.isfile()]
                if len(members) != 1:
                    raise RuntimeError(f"Expected one executable in {archive_name}, found {len(members)}")
                tar.extract(members[0], directory, filter="data")
                executable = directory / members[0].name
                inspected = run(["file", str(executable)], capture_output=True)
                print(inspected.stdout.strip())
                if "ELF" not in inspected.stdout:
                    raise RuntimeError(f"Archive does not contain a Linux ELF executable: {archive_name}")
        print(f"Release verification passed: {metadata['url']}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", required=True, help="OWNER/REPOSITORY")
    parser.add_argument("--tag", required=True, help="Release tag, for example v1.0.0")
    return parser.parse_args()


if __name__ == "__main__":
    arguments = parse_args()
    verify(arguments.repo, arguments.tag)
