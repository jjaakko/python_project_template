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

- Run `uv sync` in host machine
- Run `uv run pre-commit install`
- Run `docker compose up --watch` to launch the project in watch mode
- Install Taskfile
   - task format
   - task lint
   - task start
   - task test
