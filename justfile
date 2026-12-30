set shell := ["bash", "-euo", "pipefail", "-c"]

pyinfra := "uv run pyinfra inventory.py"

# List available recipes
default:
    @just --list

# Apply deploy (e.g. just run, just run @local, just run geko, just run @local desktop, just run @local desktop/cosmic)
run host="all" task="" *args:
    {{pyinfra}} "{{ if task == "" { "deploy.py" } else if path_exists("tasks/" + task + "/deploy.py") == "true" { "tasks/" + task + "/deploy.py" } else { "tasks/" + task + ".py" } }}" --use-sudo-password {{ if host != "all" { "--limit " + host } else { "" } }} {{args}}

# Preview deploy (e.g. just dry, just dry @local, just dry geko, just dry @local desktop)
dry host="all" task="" *args:
    {{pyinfra}} "{{ if task == "" { "deploy.py" } else if path_exists("tasks/" + task + "/deploy.py") == "true" { "tasks/" + task + "/deploy.py" } else { "tasks/" + task + ".py" } }}" --use-sudo-password --dry {{ if host != "all" { "--limit " + host } else { "" } }} {{args}}

# Show resolved inventory and host data
inventory:
    {{pyinfra}} debug-inventory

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

# Run all checks (lint, format, typecheck)
check: lint typecheck
    uv run ruff format --check .
