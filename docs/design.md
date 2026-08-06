# GitHub Actions Nuitka Release Demo - Design

## Goal

Provide a minimal Python application that is compiled with Nuitka in a Conda
environment, then released automatically by GitHub Actions for Linux x64 and
Linux ARM64 when a `v*` Git tag is pushed.

## Current Scope

1. The application prints its version plus build-time and run-time OS, CPU,
   Python, and Conda information.
2. `build.py` is the only build entry point. It creates a native executable,
   runs it, packages it as `tar.gz`, and creates a SHA-256 checksum.
3. Local validation runs on the developer's macOS x64 host in the existing
   `dev2506` Conda environment.
4. GitHub Actions builds on native `ubuntu-24.04` (x64) and
   `ubuntu-24.04-arm` (ARM64) runners. Every runner executes the generated
   binary before publishing it.
5. A separate release job creates one GitHub Release only after both native
   builds succeed.

## Repository Layout

```text
.
├── .github/workflows/release.yml  # tag-triggered native builds and release
├── docs/                          # design and final verification evidence
├── evaluations/verify_release.py  # verifies an already published release
├── src/github_actions_nuitka_demo # demo application package
├── tests/                         # pytest coverage for stable behavior
├── build.py                       # local and CI build entry point
├── environment.yml                # reproducible Conda build environment
├── pyproject.toml                 # Python tooling configuration
└── README.md                      # usage and release instructions
```

## Build Design

`build.py` receives an optional version. It obtains the version from the Git
tag in CI and falls back to `0.0.0-dev` locally. Before invoking Nuitka, it
generates an internal Python module containing build metadata. The application
imports that module, so the distributed binary reports the exact build
environment without requiring Conda to be installed by its user.

Nuitka uses `--onefile` to produce one executable. The script then executes
that executable, requires the expected success marker in stdout, creates a
gzip archive, and writes a matching `.sha256` file. Failures stop the build
with diagnostic output.

The archive name is stable and searchable:

```text
hello-nuitka-linux-x64-v1.0.0.tar.gz
hello-nuitka-linux-arm64-v1.0.0.tar.gz
```

The local macOS validation creates the equivalent `macos-x64` archive but it
is not a GitHub Release target in this phase.

## GitHub Actions Design

The workflow runs for pushed tags matching `v*` and has `contents: write`
permission. Its build matrix supplies an explicit runner and normalized
architecture name. Each matrix job checks out the tag, creates the Conda
environment from `environment.yml`, runs pytest, invokes `build.py`, executes
the native binary as part of `build.py`, and uploads its packaged output as a
temporary workflow artifact.

The release job waits for the complete matrix, downloads both artifacts,
verifies their checksums, and creates the GitHub Release using the tag that
triggered the workflow. This single-writer structure prevents concurrent jobs
from racing to create the same release.

## Verification Criteria

Success requires all of the following:

1. Local `dev2506` build completes and its macOS native executable runs.
2. Unit tests pass locally and in each GitHub Actions matrix job.
3. Both GitHub-hosted Linux runners compile and run their native binary.
4. The `v1.0.0` GitHub Release contains exactly the two Linux archives and
   their checksum files.
5. `evaluations/verify_release.py` downloads release metadata, verifies asset
   names and SHA-256 values, and inspects archive contents.

## Deliberately Deferred

Windows/macOS release builds, Kylin self-hosted runners, code signing, SBOM,
and changelog automation are outside this minimal validation project.
