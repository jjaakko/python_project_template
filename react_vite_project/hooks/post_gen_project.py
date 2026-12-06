"""Refresh dependency versions and print next steps after project generation."""

import shutil
import subprocess
import sys
from pathlib import Path


PROJECT_ROOT = Path.cwd()
MINIMUM_RELEASE_AGE_MINUTES = "5760"


def refresh_lockfile() -> None:
    """Resolve currently eligible dependency versions into the generated lockfile."""
    if shutil.which("pnpm") is None:
        sys.exit("ERROR: pnpm is required to refresh the generated lockfile.")

    lockfile_path = PROJECT_ROOT / "pnpm-lock.yaml"
    lockfile_path.unlink(missing_ok=True)
    subprocess.run(
        [
            "pnpm",
            "install",
            "--lockfile-only",
            f"--config.minimum-release-age={MINIMUM_RELEASE_AGE_MINUTES}",
        ],
        cwd=PROJECT_ROOT,
        check=True,
    )


def print_next_steps() -> None:
    """Tell the user how to enter and install the generated project."""
    print(
        "\nProject created successfully."
        f"\n  cd {PROJECT_ROOT}"
        "\n  pnpm install"
    )


refresh_lockfile()
print_next_steps()
