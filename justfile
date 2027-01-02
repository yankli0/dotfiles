set shell := ["bash", "-euo", "pipefail", "-c"]

# List available recipes
default:
    @just --list

# List task names
tasks:
    @echo desktop
    @echo server
    @find tasks -name '*.py' -printf '%P\n' | sed 's/\.py$//' | sort

# Show hosts and their settings
inventory:
    uv run pyinfra inventory.py debug-inventory

# Apply a task or the full deployment
[arg("hostname", long)]
run $target $task="deploy" $hostname="" *$flags:
    uv run pyinfra inventory.py deploy.py --limit "$target" --data "task=$task" --use-sudo-password $flags

# Preview changes on the target
[arg("hostname", long)]
dry $target $task="deploy" $hostname="" *$flags:
    uv run pyinfra inventory.py deploy.py --limit "$target" --data "task=$task" --use-sudo-password --dry $flags

# Run linter
lint:
    uv run ruff check .

# Format code
format:
    uv run ruff format .

# Run type checker
typecheck:
    uv run ty check

# Auto-fix lint issues and format code
fix:
    uv run ruff check --fix .
    uv run ruff format .

# Check shell syntax offline
syntax:
    @for script in scripts/*.sh; do bash -n "$script"; done
    zsh -n files/zsh/zshrc

# Run all offline checks
check: lint typecheck syntax
    uv run ruff format --check .
