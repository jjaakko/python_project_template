# {{ cookiecutter.project_name }}

{{ cookiecutter.project_description }}

## Development

This project uses:
- Python {{ cookiecutter.python_version }}
- uv package manager
- Docker & docker compose for development
- pre-commit hooks for code quality
- ruff for linting and formatting

### Setup

- Install [uv](https://docs.astral.sh/uv/getting-started/installation/)
- Run `uv sync` in host machine
- Run `uv run pre-commit install`
- Run `docker compose up --watch` to launch the project in watch mode
- To use Task to easyly run tasks defined in [taskfile](Taskfile.yml), [install taskfile](https://taskfile.dev/installation/)
   - task format
   - task lint
   - task start
   - task test (to run tests the container has to be running)
