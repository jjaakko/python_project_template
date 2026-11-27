"""Reject a `python_version` that is older than `min_python_version`."""

import sys


def parse_version(version: str) -> tuple[int, ...]:
    """Turn a version string like "3.12" into a comparable tuple like (3, 12)."""
    return tuple(int(part) for part in version.split("."))


python_version = parse_version("{{ cookiecutter.python_version }}")
min_python_version = parse_version("{{ cookiecutter.min_python_version }}")
if python_version < min_python_version:
    sys.exit("ERROR: python_version must be >= min_python_version")
