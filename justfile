[arg("hostname", long)]
run $target $file="deploy.py" $hostname="":
    uv run pyinfra inventory.py "$file" --limit "$target" --use-sudo-password

[arg("hostname", long)]
dry $target $file="deploy.py" $hostname="":
    uv run pyinfra inventory.py "$file" --limit "$target" --use-sudo-password --dry

check:
    uv run ruff check .
    uv run ruff format --check .
    uv run ty check
