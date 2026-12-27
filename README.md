# Dotfiles

Fedora (`dnf`) machine provisioning with `pyinfra` (`infra/`) and user dotfiles with `chezmoi` (`chezmoi/`).

All provisioning — pyinfra tasks, COSMIC theme bundles, and `chezmoi` templates — runs directly from your local checkout (applied directly on `@local` and synced over SSH to remote hosts).

> **Note:** Package and Flatpak lists are additive — removing an entry from `infra/group_data/` stops installing it on new machines, but does not uninstall it from existing ones.

## Layout

- `infra/` — pyinfra inventory (`workstations` / `servers`), `group_data/`, tasks, custom operations, and COSMIC theme assets
- `chezmoi/` — user dotfiles and templates (`.chezmoidata.toml` documents the minimal data contract passed from `infra/`)
- `scripts/` — bootstrap scripts for control host (`host.sh`) and nodes (`node.sh`)
- `docs/` — documentation and agent conventions

## Host

Bootstrap the control host (installs `uv` and Tailscale, syncs this repo, and installs project dependencies; requires `sudo` for Tailscale):

```sh
curl -fsSL https://raw.githubusercontent.com/yankli0/dotfiles/main/scripts/host.sh | bash
```

Preview (`--dry`) and apply configuration to all hosts:

```sh
cd ~/.config/dotfiles-repo
uv run pyinfra infra/inventory.py infra/deploy.py --use-sudo-password --dry
uv run pyinfra infra/inventory.py infra/deploy.py --use-sudo-password
```

## Add a new device

### Step 1: Register the device

Add the machine to `workstations` or `servers` in `infra/inventory.py` with its `machine_name` and any per-host overrides (group defaults live in `infra/group_data/`).

### Step 2: Connect the new machine to Tailscale

Run on the new Fedora machine:

```sh
curl -fsSL https://raw.githubusercontent.com/yankli0/dotfiles/main/scripts/node.sh | bash
sudo tailscale up --ssh --hostname=<name>
```

*(If not using Tailscale SSH, run `sudo tailscale up --hostname=<name>`, enable `sshd`, and copy your SSH key with `ssh-copy-id <name>`.)*

### Step 3: Provision from the control host

Verify SSH (`ssh <name> true`), then preview (`--dry`) and apply:

```sh
cd ~/.config/dotfiles-repo
uv run pyinfra infra/inventory.py infra/deploy.py --limit <name> --use-sudo-password --dry
uv run pyinfra infra/inventory.py infra/deploy.py --limit <name> --use-sudo-password
```

### Step 4: Post-deploy (optional)

- **Shell / Desktop (`workstations`):** log out and back in so `zsh`, `SSH_AUTH_SOCK`, and Flatpak apps take effect.
- **COSMIC Theme (`desktop.cosmic_theme`):** open **COSMIC Settings → Desktop → Appearance** and select the installed theme bundle.
- **Proton Pass (`ssh_agent.source: proton_pass`):** run `pass-cli login` on the new machine (with desktop keyring unlocked); `proton-pass-ssh-agent.path` starts the SSH agent automatically.
- **Syncthing:** open `http://127.0.0.1:8384` locally, or `https://<name>.<tailnet>.ts.net:8384` for any host (exposed automatically via `tailscale serve`).
  - **Security:** set a GUI username & password in **Settings → GUI** — `insecure-skip-host-check` + Tailscale Serve leave the GUI unauthenticated to tailnet peers and vulnerable to local DNS rebinding until GUI auth is enabled.
  - *(For Tailscale/LAN-only syncing: disable Global Discovery & Relaying in Settings → Connections, and set peer addresses to `tcp://<name>:22000, quic://<name>:22000, dynamic`.)*
