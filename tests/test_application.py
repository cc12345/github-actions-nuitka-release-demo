"""Behavior tests for source execution and release naming helpers."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE_ROOT = ROOT / "src"


def test_source_application_prints_successful_runtime_report() -> None:
    completed = subprocess.run(
        [sys.executable, "-m", "github_actions_nuitka_demo"],
        cwd=ROOT,
        env={"PYTHONPATH": str(SOURCE_ROOT)},
        check=True,
        capture_output=True,
        text=True,
    )
    lines = completed.stdout.splitlines()
    assert lines[0] == "HELLO_NUITKA_RELEASE_DEMO_OK"
    report = json.loads("\n".join(lines[1:]))
    assert report["application"] == "github-actions-nuitka-release-demo"
    assert report["runtime"]["python_version"]


def test_normalized_release_identifiers_are_supported() -> None:
    sys.path.insert(0, str(ROOT))
    import build

    assert build.normalized_os() in {"linux", "macos", "windows"}
    assert build.normalized_architecture() in {"x64", "arm64"}


def test_archive_names_preserve_all_version_components() -> None:
    sys.path.insert(0, str(ROOT))
    import build

    archive, checksum = build.archive_paths(Path("dist/hello-nuitka-linux-x64-v1.0.0"))
    assert archive.name == "hello-nuitka-linux-x64-v1.0.0.tar.gz"
    assert checksum.name == "hello-nuitka-linux-x64-v1.0.0.tar.gz.sha256"
