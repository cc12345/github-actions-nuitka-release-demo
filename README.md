# GitHub Actions Nuitka Release Demo

This project demonstrates a complete native-release path for a small Python
program: Conda environment, Nuitka compilation, native smoke test, GitHub
Actions builds for Linux x64 and ARM64, and GitHub Release assets.

## Local Validation

The project uses the existing `dev2506` environment for the host validation.
Install the two declared build tools into that environment once:

```bash
conda run --no-capture-output -n dev2506 python -m pip install "Nuitka>=2.6,<3" "pytest>=8.0"
conda run --no-capture-output -n dev2506 python -m pytest
conda run --no-capture-output -n dev2506 python -u build.py --version v1.0.0
```

The generated `dist/` directory contains a native executable, a compressed
release archive, and a SHA-256 checksum. The build script runs the executable
before the archive is created.

## GitHub Release

Push the default branch first, then create an annotated version tag:

```bash
git push origin main
git tag -a v1.0.0 -m "Release v1.0.0"
git push origin v1.0.0
```

The tag triggers `.github/workflows/release.yml`. It builds the application on
native GitHub-hosted Ubuntu x64 and ARM64 runners, executes both binaries,
then publishes these files to the `v1.0.0` Release:

```text
hello-nuitka-linux-x64-v1.0.0.tar.gz
hello-nuitka-linux-x64-v1.0.0.tar.gz.sha256
hello-nuitka-linux-arm64-v1.0.0.tar.gz
hello-nuitka-linux-arm64-v1.0.0.tar.gz.sha256
```

## Published Release Verification

After GitHub Actions completes, validate the actual Release from an
authenticated machine:

```bash
conda run --no-capture-output -n dev2506 python -u evaluations/verify_release.py \
  --repo cc12345/github-actions-nuitka-release-demo \
  --tag v1.0.0
```

The evaluator checks the Release asset list, downloads the assets, validates
SHA-256 digests, and verifies each archive contains a Linux ELF executable.
Native execution is performed on the corresponding GitHub runner during the
workflow itself.
