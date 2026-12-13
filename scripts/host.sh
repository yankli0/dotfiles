#!/usr/bin/env bash
set -e

REPO_URL="https://github.com/yankli0/dotfiles.git"

curl -LsSf https://astral.sh/uv/install.sh | sh
curl -fsSL https://tailscale.com/install.sh | sh
export PATH="$HOME/.local/bin:$PATH"

if [ -d "$HOME/dotfiles/.git" ]; then
    git -C "$HOME/dotfiles" pull --ff-only
else
    git clone "$REPO_URL" "$HOME/dotfiles"
fi

cd "$HOME/dotfiles"
uv sync
