# Plan: newest ruff, prek, `use_docker` toggle, min vs installed Python version

## Context

Cookiecutter template at `uv_package/`. The generated project lives in
`uv_package/{{ cookiecutter.project_slug }}/`. Today:

- ruff is pinned to `0.11.4` in `pyproject.toml`, an unused `RUFF_VERSION` var sits in
  `Taskfile.yml`, and the pre-commit hooks run unpinned `uvx ruff`.
- pre-commit is used, should become [prek](https://prek.j178.dev/) (drop-in, reads
  `.pre-commit-config.yaml` as-is).
- `use_docker` and `use_github_actions` exist in `cookiecutter.json` but are not used anywhere.
- `python_version` is used both as minimum supported version (`requires-python`, ruff
  `target-version`) and as the installed version (`.python-version`, Dockerfile).

## Decisions made with the user

- Dev dependencies (`ruff`, `pytest`, `prek`) are added at generation time with
  `uv add --dev` in a post-gen hook, so each new project gets the newest versions allowed by
  `[tool.uv] exclude-newer = "4 days"`.
- uv is required. Generation fails with an error if uv is missing.
- New variable `min_python_version` (default `"3.12"`). `python_version` is the installed version.
- The default for `python_version` is computed at prompt time: newest installed **uv-managed**
  CPython (no pre-releases, no free-threaded variants) that is `>= min_python_version`.
- `use_github_actions`: add an empty placeholder folder only (`.github/workflows/.gitkeep`).
- Keep the YAML config (`.pre-commit-config.yaml`), do not convert to `prek.toml`.
- Dockerfile: keep Astral's `uv:pythonX.Y` image (Docker's Python inside) but move from
  `bookworm-slim` to `trixie-slim` (no bookworm image exists for Python 3.15) and pin the uv
  version in the tag. Drop `--no-dev` because the container is used for development and tests.

## Verified facts

- Latest versions as of 2026-11-27: ruff 0.17.6 (2026-11-19), prek 0.5.12, pytest 9.2.0,
  `pre-commit/pre-commit-hooks` v6.0.0, uv 0.13.10.
- Image tags that exist: `ghcr.io/astral-sh/uv:0.13.10-python3.12-trixie-slim`,
  `ghcr.io/astral-sh/uv:0.13.10-python3.15-trixie-slim` (and 3.13, 3.14 trixie).
  `python3.15-bookworm-slim` does not exist.
- Cookiecutter `pre_prompt` hook (cookiecutter >= 2.4): runs before any prompt, in the root of a
  temporary copy of the template dir, gets no template variables, may rewrite
  `cookiecutter.json`. Non-zero exit aborts.
- `uv python list --only-installed --python-preference only-managed --output-format json`
  returns a list of objects with keys including `version` (e.g. `"3.15.0rc1"`),
  `version_parts` (`{"major": 3, "minor": 15, "patch": 0}`), `implementation` (`"cpython"`),
  `variant` (`"default"`, free-threaded builds have another value).
- Boolean variables in `cookiecutter.json` (`true`/`false`) give a yes/no prompt and a real
  bool in templates. In hook files `{{ cookiecutter.use_docker }}` renders as `True`/`False`.

## Constraints from user's global instructions

- Never remove commented-out lines (e.g. `# always_run: true` in `.pre-commit-config.yaml`,
  commented `CMD`/`ENTRYPOINT` in Dockerfile, commented `develop.watch` in `compose.yml`).
- Comments go on the line above code, never trailing.
- Use `pathlib`, type hints in function definitions.

## Steps

### Update `uv_package/cookiecutter.json`

```json
{
    "project_name": "My Python Project",
    "project_slug": "{{ cookiecutter.project_name.lower().replace(' ', '_').replace('-', '_') }}",
    "project_description": "A Python project using uv package manager",
    "author_name": "Your Name",
    "author_email": "your.email@example.com",
    "min_python_version": "3.12",
    "python_version": "3.12",
    "use_docker": true,
    "use_github_actions": true
}
```

`python_version` here is only a fallback. The `pre_prompt` hook overwrites it.

### Add `uv_package/hooks/pre_prompt.py`

Fails if uv is missing, then sets the `python_version` default to the newest installed
uv-managed CPython minor version that is `>= min_python_version`.

```python
import json
import shutil
import subprocess
import sys
from pathlib import Path

CONFIG = Path("cookiecutter.json")


def parse_version(version: str) -> tuple[int, ...]:
    return tuple(int(part) for part in version.split("."))


def require_uv() -> None:
    if shutil.which("uv") is None:
        sys.exit("ERROR: uv is required: https://docs.astral.sh/uv/getting-started/installation/")


def newest_managed_python(min_version: str) -> str:
    result = subprocess.run(
        [
            "uv", "python", "list",
            "--only-installed",
            "--python-preference", "only-managed",
            "--output-format", "json",
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    minors = {
        f"{p['version_parts']['major']}.{p['version_parts']['minor']}"
        for p in json.loads(result.stdout)
        # Skip pre-releases (e.g. 3.15.0rc1), free-threaded builds and non-CPython
        if p["implementation"] == "cpython"
        and p["variant"] == "default"
        and p["version"].replace(".", "").isdigit()
    }
    candidates = [v for v in minors if parse_version(v) >= parse_version(min_version)]
    if not candidates:
        sys.exit(f"ERROR: no uv-managed Python >= {min_version}, run: uv python install")
    return max(candidates, key=parse_version)


require_uv()
config = json.loads(CONFIG.read_text())
config["python_version"] = newest_managed_python(config["min_python_version"])
CONFIG.write_text(json.dumps(config, indent=4))
```

Known limitation: it filters against the default `min_python_version`, not the value the user
types. The `pre_gen_project` check covers that.

### Add `uv_package/hooks/pre_gen_project.py`

Rejects `python_version < min_python_version`.

```python
import sys


def parse_version(version: str) -> tuple[int, ...]:
    return tuple(int(part) for part in version.split("."))


if parse_version("{{ cookiecutter.python_version }}") < parse_version("{{ cookiecutter.min_python_version }}"):
    sys.exit("ERROR: python_version must be >= min_python_version")
```

### Add `uv_package/hooks/post_gen_project.py`

Runs in the generated project root. Order matters: remove optional files first, then add deps.
`check=True` makes a failing `uv add` abort generation (cookiecutter cleans up the output dir).

```python
import shutil
import subprocess
from pathlib import Path

DOCKER_FILES = [Path("Dockerfile"), Path("compose.yml"), Path(".dockerignore")]
GITHUB_DIR = Path(".github")
DEV_DEPENDENCIES = ["ruff", "pytest", "prek"]


def remove_docker_files() -> None:
    for path in DOCKER_FILES:
        path.unlink(missing_ok=True)


def remove_github_dir() -> None:
    shutil.rmtree(GITHUB_DIR, ignore_errors=True)


def add_dev_dependencies() -> None:
    subprocess.run(["uv", "add", "--dev", *DEV_DEPENDENCIES], check=True)


if not {{ cookiecutter.use_docker }}:
    remove_docker_files()
if not {{ cookiecutter.use_github_actions }}:
    remove_github_dir()
add_dev_dependencies()
```

### Add the GitHub Actions placeholder

Create empty file `uv_package/{{ cookiecutter.project_slug }}/.github/workflows/.gitkeep`.

### Update `pyproject.toml` (template)

- `requires-python = ">={{ cookiecutter.min_python_version }}"`
- Remove the hard-coded dev dependencies. Remove the whole `[dependency-groups]` table;
  `uv add --dev` creates it.
- Keep `[tool.uv]` with its comment and `exclude-newer = "4 days"` unchanged.

### Update `ruff.toml` (template)

Use the minimum supported version:

```toml
# Assume Python {{ cookiecutter.min_python_version }}
target-version = "py{{ cookiecutter.min_python_version.replace('.', '') }}"
```

Keep the rest unchanged.

### Update `.pre-commit-config.yaml` (template)

- Header comments: point to prek (`https://prek.j178.dev`). Keep the hooks link line.
- `pre-commit/pre-commit-hooks` `rev: v3.2.0` → `rev: v6.0.0`.
- `formatter` entry: `uvx ruff format --verbose` → `uv run ruff format --verbose`.
- `linter` entry: `uvx ruff check --fix --verbose` → `uv run ruff check --fix --verbose`.
- `pytest` entry, depending on `use_docker`:

  ```yaml
  {%- if cookiecutter.use_docker %}
          entry: docker exec {{ cookiecutter.project_slug }}-app uv run pytest tests --verbose
  {%- else %}
          entry: uv run pytest tests --verbose
  {%- endif %}
  ```

  Check the rendered indentation and whitespace in both variants.
- Keep all `# always_run: true` comment lines.

### Update `Taskfile.yml` (template)

- Remove the `vars:` block with the unused `RUFF_VERSION`.
- Wrap the `start` task in `{% if cookiecutter.use_docker %} ... {% endif %}`.
- `test` cmd: `docker exec {{ cookiecutter.project_slug }}-app uv run pytest tests --verbose` when
  `use_docker`, otherwise `uv run pytest tests --verbose`.
- Keep the existing `'{{ "{{" }} .USER_WORKING_DIR {{ "}}" }}'` escaping.

### Update `Dockerfile` (template)

- Base image:
  `FROM ghcr.io/astral-sh/uv:0.13.10-python{{ cookiecutter.python_version }}-trixie-slim`.
  Add a comment above it saying the uv version is pinned on purpose and must be bumped by hand.
- Remove `--no-dev` from both `uv sync --frozen` commands.
- Keep all commented lines.

### Update `compose.yml` (template)

- Remove the `figures` bind mount (the 3 lines `- type: bind` / `source: figures` /
  `target: /app/figures`). The template never creates `figures/`, and a bind mount with a missing
  source fails. These are active lines, not commented ones, so removing them is allowed.
- Keep the commented `develop.watch` block unchanged.

### Drop `--watch`

The `develop.watch` section in `compose.yml` is commented out (volume binds are used instead),
so `--watch` has nothing to do.

- `Taskfile.yml` `start` task: `docker compose up --watch` → `docker compose up`.
- Template `README.md`: change "Run `docker compose up --watch` to launch the project in watch
  mode" to "Run `docker compose up` to launch the project".

### Update template `README.md`

- Bullets: "Python {{ cookiecutter.python_version }} (supports >= {{ cookiecutter.min_python_version }})",
  "prek hooks for code quality". Show the Docker bullet only when `use_docker`.
- Setup: `uv run pre-commit install` → `uv run prek install`. Keep the `uv sync` step, reworded
  as needed after cloning or pulling (the post-gen hook already created `.venv` and `uv.lock`).
- Docker steps (`docker compose up`, `task start`, the note that tests need the container
  running) only when `use_docker`.

### Update root `README.md`

- Requirements: cookiecutter >= 2.4 (needed for `pre_prompt`), uv installed, at least one
  uv-managed Python (`uv python install`).
- Mention that generation runs `uv add --dev ruff pytest prek` and needs network access.
- Fix the typo "crearting".

## Verification

Run from the repo root, output to a temp dir:

- `cookiecutter uv_package --no-input -o /tmp/cc_docker`: check that `python_version` defaults
  to the newest uv-managed Python, that `pyproject.toml` has `requires-python = ">=3.12"` and the
  dev group with `ruff>=…`, `pytest>=…`, `prek>=…`, that `uv.lock` exists, that Docker files and
  `.github/workflows/.gitkeep` exist, and that `ruff.toml` has `target-version = "py312"`.
- `cookiecutter uv_package --no-input -o /tmp/cc_nodocker use_docker=no use_github_actions=no`:
  no `Dockerfile`, `compose.yml`, `.dockerignore`, `.github`; Taskfile has no `start` task and a
  local `test`; pre-commit pytest hook uses `uv run pytest`; README has no Docker steps.
- `cookiecutter uv_package --no-input -o /tmp/cc_bad python_version=3.11`: fails with the
  `pre_gen_project` error.
- In each generated project: `git init && uv run prek install && uv run prek run --all-files`
  passes, and `uv run pytest tests` passes (Docker variant: via `task test` with the container
  running).
- In the Docker variant: `docker compose build` succeeds.

