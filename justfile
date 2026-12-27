set shell := ["bash", "-euo", "pipefail", "-c"]

pyinfra := "uv run pyinfra inventory.py"

# List available recipes
default:
    @just --list

# Apply deploy (e.g. just run, just run @local, just run geko, just run @local desktop)
run host="all" module="" *args:
    {{pyinfra}} {{ if module != "" { "modules." + module + ".apply" } else { "deploy.py" } }} --use-sudo-password {{ if host != "all" { "--limit " + host } else { "" } }} {{args}}

# Preview deploy (e.g. just dry, just dry @local, just dry geko, just dry @local desktop)
dry host="all" module="" *args:
    {{pyinfra}} {{ if module != "" { "modules." + module + ".apply" } else { "deploy.py" } }} --use-sudo-password --dry {{ if host != "all" { "--limit " + host } else { "" } }} {{args}}

# Show resolved inventory and host data
inventory:
    {{pyinfra}} debug-inventory
