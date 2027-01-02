#!/usr/bin/env bash
set -euo pipefail

REPO_URL="https://github.com/yankli0/dotfiles.git"
REPO_DIR="${DOTFILES_DIR:-$HOME/.config/dotfiles-repo}"

export PATH="$HOME/.local/bin:$PATH"

if ! command -v uv >/dev/null 2>&1; then
    curl -fsSL https://astral.sh/uv/install.sh | sh
fi

if ! command -v just >/dev/null 2>&1 || ! command -v git >/dev/null 2>&1; then
    sudo dnf install -y just git
fi

if ! command -v tailscale >/dev/null 2>&1; then
    curl -fsSL https://tailscale.com/install.sh | sh
fi

if [ -d "$REPO_DIR/.git" ]; then
    git -C "$REPO_DIR" pull --ff-only
else
    mkdir -p "$(dirname "$REPO_DIR")"
    git clone "$REPO_URL" "$REPO_DIR"
fi

cd "$REPO_DIR"
uv sync
