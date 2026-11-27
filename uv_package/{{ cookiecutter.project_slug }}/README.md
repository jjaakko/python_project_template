# {{ cookiecutter.project_name }}

{{ cookiecutter.project_description }}

## Development

This project uses:
- Python {{ cookiecutter.python_version }} (supports >= {{ cookiecutter.min_python_version }})
- uv package manager
{%- if cookiecutter.use_docker %}
- Docker & docker compose for development
{%- endif %}
- prek hooks for code quality
- ruff for linting and formatting

### Setup

- Install [uv](https://docs.astral.sh/uv/getting-started/installation/)
- Run `uv sync` in host machine after cloning or pulling changes
- Run `uv run prek install`
{%- if cookiecutter.use_docker %}
- Run `docker compose up` to launch the project
{%- endif %}
- To use Task to easyly run tasks defined in [taskfile](Taskfile.yml), [install taskfile](https://taskfile.dev/installation/)
   - task format
   - task lint
{%- if cookiecutter.use_docker %}
   - task start
   - task test (to run tests the container has to be running)
{%- else %}
   - task test
{%- endif %}
