"""Tests for {{ cookiecutter.project_slug }}."""

from {{ cookiecutter.project_slug }} import main


def test_main(capsys):
    """Test the main function."""
    main()
    captured = capsys.readouterr()
    assert captured.out == "Hello from {{ cookiecutter.project_slug }}!\n"