set shell := ["bash", "-euo", "pipefail", "-c"]

pyinfra := "uv run pyinfra inventory.py"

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
    {{pyinfra}} debug-inventory

# Apply a task or the full deployment
run host task="deploy" *args:
    {{pyinfra}} deploy.py --use-sudo-password \
        --limit {{quote(if host == "all" { "*" } else { host })}} \
        --data task={{quote(task)}} {{args}}

# Preview changes
dry host task="deploy" *args: (run host task "--dry" args)

# Use an inventory name on this computer
local machine task="deploy" *args:
    DOTFILES_LOCAL_MACHINE={{quote(machine)}} \
        just run @local {{quote(task)}} {{args}}

# Preview a local deployment
dry-local machine task="deploy" *args: (local machine task "--dry" args)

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

# Check shell scripts, application files and templates offline
syntax:
    uv run python scripts/check_assets.py
    @for script in scripts/*.sh; do bash -n "$script"; done
    zsh -n files/zsh/zshrc

# Run all offline checks
check: lint typecheck syntax
    uv run ruff format --check .
