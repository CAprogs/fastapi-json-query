[private]
default:
    @just --list --list-prefix " ➫ " --unsorted

APP_ENTRYPOINT := "main.py"

# install all dependencies
install:
    @uv sync --frozen --all-groups
    @echo "Checking pre-commit config consistency"
    @uv run pre-commit validate-config
    @echo "\nInstalling pre-commit hooks\n"
    @uv run pre-commit install --install-hooks
    @echo "\nChecking for hook updates\n"
    @uv run pre-commit autoupdate

# Run pre-commit checks and hooks on modified files only
test:
    @echo "\nRunning pre-commit on all files\n"
    @uv run pre-commit run --all-files

# Run the API
serve: install
    @uv run fastapi run {{APP_ENTRYPOINT}}
