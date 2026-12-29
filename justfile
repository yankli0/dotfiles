set shell := ["bash", "-euo", "pipefail", "-c"]

pyinfra := "uv run pyinfra inventory.py"

# List available recipes
default:
    @just --list

# Apply deploy (e.g. just run, just run @local, just run geko, just run @local desktop)
run host="all" module="" *args:
    {{pyinfra}} deploy.py --use-sudo-password {{ if module != "" { "--data only_module=" + module } else { "" } }} {{ if host != "all" { "--limit " + host } else { "" } }} {{args}}

# Preview deploy (e.g. just dry, just dry @local, just dry geko, just dry @local desktop)
dry host="all" module="" *args:
    {{pyinfra}} deploy.py --use-sudo-password --dry {{ if module != "" { "--data only_module=" + module } else { "" } }} {{ if host != "all" { "--limit " + host } else { "" } }} {{args}}

# Validate host settings and test-apply dotfiles for all hosts
check:
    uv run python check.py

# Show resolved inventory and host data
inventory:
    {{pyinfra}} debug-inventory
