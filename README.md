# Dotfiles

Fedora (`dnf`) machine provisioning with `pyinfra` and `chezmoi`.

## Host

Bootstrap the host machine (installs `uv` and Tailscale, syncs this repo, and installs project dependencies; requires `sudo` for Tailscale):

```sh
curl -fsSL https://raw.githubusercontent.com/yankli0/dotfiles/main/scripts/host.sh | bash
```

Apply the configuration:

```sh
cd ~/.config/dotfiles-repo && uv run pyinfra inventory.py deploy.py --dry
```

## Node

Install Tailscale on another machine:

```sh
curl -fsSL https://raw.githubusercontent.com/yankli0/dotfiles/main/scripts/node.sh | bash
```
