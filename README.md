# Cookiecutter template for python projects

A cookiecutter template for creating uv-managed python projects, optionally using docker.

## Requirements

- [cookiecutter](https://github.com/cookiecutter/cookiecutter) >= 2.4 (needed for the `pre_prompt` hook)
  - Passing booleans on the command line (e.g. `use_docker=no`) needs cookiecutter >= 2.7
- [uv](https://docs.astral.sh/uv/getting-started/installation/) installed
- At least one uv-managed Python installed (`uv python install`)

## Usage

- Run `cookiecutter uv_package`
- The command asks details about your project and creates a python project
- The default Python version is the newest installed uv-managed Python that is >= `min_python_version`
- Generation runs `uv add --dev ruff pytest prek`, so it needs network access
- Follow the README file in the created project
