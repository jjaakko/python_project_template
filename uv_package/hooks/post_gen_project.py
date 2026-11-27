"""Remove optional files and add the newest dev dependencies to the generated project.

Runs in the generated project root. Optional files are removed first, then dev
dependencies are added. A failing `uv add` aborts generation.
"""

import shutil
import subprocess
from pathlib import Path

DOCKER_FILES = [Path("Dockerfile"), Path("compose.yml"), Path(".dockerignore")]
GITHUB_DIR = Path(".github")
DEV_DEPENDENCIES = ["ruff", "pytest", "prek"]


def remove_docker_files() -> None:
    """Delete the Docker related files."""
    for path in DOCKER_FILES:
        path.unlink(missing_ok=True)


def remove_github_dir() -> None:
    """Delete the GitHub Actions placeholder folder."""
    shutil.rmtree(GITHUB_DIR, ignore_errors=True)


def add_dev_dependencies() -> None:
    """Add the dev dependencies with uv, which also creates `.venv` and `uv.lock`."""
    subprocess.run(["uv", "add", "--dev", *DEV_DEPENDENCIES], check=True)


if not {{ cookiecutter.use_docker }}:
    remove_docker_files()
if not {{ cookiecutter.use_github_actions }}:
    remove_github_dir()
add_dev_dependencies()
