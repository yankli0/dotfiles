#!/usr/bin/env bash
set -e

REPO_URL="https://github.com/yankli0/dotfiles.git"
REPO_DIR="${DOTFILES_DIR:-$HOME/.config/dotfiles-repo}"

curl -LsSf https://astral.sh/uv/install.sh | sh
curl -fsSL https://tailscale.com/install.sh | sh
export PATH="$HOME/.local/bin:$PATH"

if [ -d "$REPO_DIR/.git" ]; then
    git -C "$REPO_DIR" pull --ff-only
else
    mkdir -p "$(dirname "$REPO_DIR")"
    git clone "$REPO_URL" "$REPO_DIR"
fi

cd "$REPO_DIR"
uv sync
