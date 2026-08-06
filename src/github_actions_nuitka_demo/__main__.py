"""Executable entry point for the Nuitka release demonstration.

The program deliberately has no third-party runtime dependency.  It prints a
stable success marker plus the environment in which it was built and is now
running, making each native artifact easy to inspect during CI validation.
"""

from __future__ import annotations

import json
import os
import platform
import sys

from github_actions_nuitka_demo import __version__
from github_actions_nuitka_demo._build_info import BUILD_INFO


def runtime_info() -> dict[str, str]:
    """Return portable runtime details without assuming Conda is installed."""
    return {
        "machine": platform.machine(),
        "os": platform.platform(),
        "python_executable": sys.executable,
        "python_implementation": platform.python_implementation(),
        "python_version": platform.python_version(),
        "conda_default_env": os.environ.get("CONDA_DEFAULT_ENV", "not-active"),
        "conda_prefix": os.environ.get("CONDA_PREFIX", "not-active"),
    }


def main() -> int:
    """Print application, embedded build, and actual runtime information."""
    report = {
        "application": "github-actions-nuitka-release-demo",
        "build": BUILD_INFO,
        "runtime": runtime_info(),
        "version": BUILD_INFO.get("version", __version__),
    }
    print("HELLO_NUITKA_RELEASE_DEMO_OK")
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
