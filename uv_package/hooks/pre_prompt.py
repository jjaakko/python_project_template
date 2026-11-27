"""Check that uv is installed and set the default `python_version` before prompting.

The default becomes the newest installed uv-managed CPython minor version that is
`>= min_python_version`. Runs in the root of a temporary copy of the template dir.
"""

import json
import shutil
import subprocess
import sys
from pathlib import Path

CONFIG = Path("cookiecutter.json")
UV_INSTALL_URL = "https://docs.astral.sh/uv/getting-started/installation/"


def parse_version(version: str) -> tuple[int, ...]:
    """Turn a version string like "3.12" into a comparable tuple like (3, 12)."""
    return tuple(int(part) for part in version.split("."))


def require_uv() -> None:
    """Abort generation if uv is not on PATH."""
    if shutil.which("uv") is None:
        sys.exit(f"ERROR: uv is required: {UV_INSTALL_URL}")


def list_managed_pythons() -> list[dict]:
    """Return the installed uv-managed Python interpreters as reported by uv."""
    result = subprocess.run(
        [
            "uv",
            "python",
            "list",
            "--only-installed",
            "--python-preference",
            "only-managed",
            "--output-format",
            "json",
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    return json.loads(result.stdout)


def is_stable_default_cpython(python: dict) -> bool:
    """Tell whether an interpreter is a final CPython release without free-threading."""
    is_cpython = python["implementation"] == "cpython"
    is_default_variant = python["variant"] == "default"
    # Pre-releases like "3.15.0rc1" contain non-digit characters
    is_final_release = python["version"].replace(".", "").isdigit()
    return is_cpython and is_default_variant and is_final_release


def to_minor_version(python: dict) -> str:
    """Return the "major.minor" version of an interpreter, e.g. "3.12"."""
    version_parts = python["version_parts"]
    return f"{version_parts['major']}.{version_parts['minor']}"


def newest_managed_python(min_version: str) -> str:
    """Return the newest installed uv-managed CPython minor version >= `min_version`."""
    stable_pythons = [p for p in list_managed_pythons() if is_stable_default_cpython(p)]
    minor_versions = {to_minor_version(p) for p in stable_pythons}
    min_version_tuple = parse_version(min_version)
    candidates = [v for v in minor_versions if parse_version(v) >= min_version_tuple]
    if not candidates:
        sys.exit(f"ERROR: no uv-managed Python >= {min_version}, run: uv python install")
    return max(candidates, key=parse_version)


require_uv()
config = json.loads(CONFIG.read_text())
config["python_version"] = newest_managed_python(config["min_python_version"])
CONFIG.write_text(json.dumps(config, indent=4))
