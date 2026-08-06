# GitHub Actions Matrix and Native Runners

## Core Idea

`strategy.matrix` defines multiple build combinations. GitHub Actions expands
one job definition into one independent job for every matrix item. The
expanded jobs are scheduled in parallel by default.

In this project, the matrix is:

```yaml
matrix:
  include:
    - runner: ubuntu-24.04
      architecture: x64
    - runner: ubuntu-24.04-arm
      architecture: arm64
```

This produces two jobs:

```text
Build Linux x64    on ubuntu-24.04
Build Linux arm64  on ubuntu-24.04-arm
```

## Matrix Expansion and `runs-on`

The key binding is:

```yaml
runs-on: ${{ matrix.runner }}
```

For each expanded job, `matrix.runner` is replaced with the value in that
matrix item. `ubuntu-24.04` selects a native Linux x64 runner, while
`ubuntu-24.04-arm` selects a native Linux ARM64 runner.

It is useful to think of the result as this conceptual loop:

```python
for item in [
    {"runner": "ubuntu-24.04", "architecture": "x64"},
    {"runner": "ubuntu-24.04-arm", "architecture": "arm64"},
]:
    run_all_steps_on(item["runner"])
```

This is only a mental model. The matrix expansion is not serial like a normal
`for` loop: GitHub creates separate jobs and normally runs them concurrently.
The matrix creates the jobs; `runs-on` selects the runner for the current job.

## Parallel and Serial Boundaries

```text
Matrix jobs: parallel by default

Build Linux x64    ─┐
                    ├─ both jobs execute independently
Build Linux arm64  ─┘

Steps inside one job: serial

checkout -> create Conda environment -> pytest -> Nuitka build and run -> upload artifact
```

`fail-fast: false` keeps the other matrix job running if one architecture
fails. This is useful for diagnosing platform-specific problems because both
logs remain available.

The `release` job is intentionally serial after the matrix:

```yaml
release:
  needs: build
```

`needs: build` waits for every expanded `build` job to succeed. It then
downloads the x64 and ARM64 artifacts, verifies checksums, and creates one
GitHub Release. This prevents parallel build jobs from racing to create the
same release.

## Naming Versus Hardware Selection

`matrix.architecture` is a label used in job and artifact names:

```yaml
name: Build Linux ${{ matrix.architecture }}
name: linux-${{ matrix.architecture }}
```

It does not change the actual CPU. Native hardware selection comes from the
runner label supplied through `runs-on`.
