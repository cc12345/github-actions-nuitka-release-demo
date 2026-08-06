# GitHub Actions Nuitka Release Demo - Verification Report

## Purpose

This report records the evidence for the demonstration project's complete
build-and-release path. It distinguishes host validation from the required
native GitHub Actions validation because a macOS x64 host cannot execute Linux
release binaries.

## Local Host Validation

**Host**: macOS 12.7.6, x86_64

**Build environment**: Conda `dev2506`, Python 3.12.11, Nuitka 2.8.10,
Clang 14.0.0

Commands executed:

```bash
conda run --no-capture-output -n dev2506 python -m pytest
conda run --no-capture-output -n dev2506 python -u build.py --version v1.0.0
./dist/hello-nuitka-macos-x64-v1.0.0
```

Observed results:

1. `pytest`: `3 passed`.
2. Nuitka produced `hello-nuitka-macos-x64-v1.0.0`.
3. The native executable printed `HELLO_NUITKA_RELEASE_DEMO_OK` and its
   embedded build information, including `dev2506`, Python 3.12.11 and x64.
4. macOS `file` inspection reported `Mach-O 64-bit executable x86_64`.
5. The generated SHA-256 checksum for
   `hello-nuitka-macos-x64-v1.0.0.tar.gz` was independently recalculated and
   matched.
6. `build.py` restored the generated `_build_info.py` placeholder after the
   build, leaving no build environment metadata in source control.

## Defect Found and Corrected During Local Verification

The first local build revealed that `Path.with_suffix()` treats the final
component of `v1.0.0` as a file suffix. It incorrectly created an archive
ending in `v1.0.tar.gz`. `build.py` now appends archive extensions as literal
text, and an automated test asserts the complete `v1.0.0` filename. The local
`dist/` folder may retain that early ignored temporary file; only correctly
named `v1.0.0` assets are considered release candidates.

## GitHub Actions Validation

**Final status: passed.** The public repository is
`https://github.com/cc12345/github-actions-nuitka-release-demo`, and the
authenticated token was granted the required `workflow` scope before source
and tag publication.

The executed online acceptance chain was:

```text
push v1.0.0
  -> Ubuntu 24.04 x64: pytest -> Nuitka -> execute x64 binary
  -> Ubuntu 24.04 ARM64: pytest -> Nuitka -> execute ARM64 binary
  -> checksum verification -> GitHub Release asset publication
  -> local release metadata, archive, checksum, and ELF inspection
```

The successful workflow was [run 31071604219](https://github.com/cc12345/github-actions-nuitka-release-demo/actions/runs/31071604219).
Both native build jobs passed their source tests, Nuitka compilation, native
binary execution, and artifact upload. The release job verified the checksums
and published [Release v1.0.0](https://github.com/cc12345/github-actions-nuitka-release-demo/releases/tag/v1.0.0).

The published assets are:

1. `hello-nuitka-linux-x64-v1.0.0.tar.gz`
2. `hello-nuitka-linux-x64-v1.0.0.tar.gz.sha256`
3. `hello-nuitka-linux-arm64-v1.0.0.tar.gz`
4. `hello-nuitka-linux-arm64-v1.0.0.tar.gz.sha256`

The independent local evaluator downloaded all four assets, verified their
SHA-256 values, and found one ELF executable in each archive. The x64 asset is
an `ELF 64-bit ... x86-64` executable and the ARM64 asset is an
`ELF 64-bit ... ARM aarch64` executable.

The first online run found a reproducible Conda-specific issue: Nuitka's
static Python linkage first required `libpython-static`, then failed to link
that library with the GitHub runner's GCC 13 because of
`__warn_memset_zero_len`. The build now uses Nuitka's
`--static-libpython=no` option, avoiding the incompatible static-link path.

The subsequent native x64 and ARM64 builds, binary executions, artifact
uploads, and checksum verification all passed. The first release attempt then
found that its job does not check out source, so GitHub CLI could not infer a
repository. The release command now receives the explicit GitHub repository
name.

## Reproduction Commands

```bash
conda run --no-capture-output -n dev2506 python -u build.py --version v1.0.0
conda run --no-capture-output -n dev2506 python -u evaluations/verify_release.py \
  --repo cc12345/github-actions-nuitka-release-demo \
  --tag v1.0.0
```
