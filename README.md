# Dotfiles

## Host

Bootstrap the host machine (installs `uv` and Tailscale, syncs this repo, and installs project dependencies):

```sh
curl -fsSL https://raw.githubusercontent.com/yankli0/dotfiles/main/scripts/host.sh | bash
```

Apply the configuration:

```sh
cd ~/dotfiles && uv run pyinfra inventory.py deploy.py --dry
```

## Node

Install Tailscale on another machine:

```sh
curl -fsSL https://raw.githubusercontent.com/yankli0/dotfiles/main/scripts/node.sh | bash
```
