# Dotfiles

Fedora (`dnf`) machine provisioning with standard `pyinfra` (`inventory.py`, `group_data/`, `deploy.py`, `tasks/`, `templates/`, `files/`, `operations/`).

All provisioning — packages, services, config templates, COSMIC theme bundles, and secrets — runs directly from your local checkout (applied directly on `@local` and synced over SSH to remote hosts).

> **Note:** Package and Flatpak lists are additive — removing an entry from `group_data/` stops installing it on new machines, but does not uninstall it from existing ones.

## Layout

- `inventory.py` — pyinfra inventory (`workstations` / `servers`) and per-host overrides (targets the current machine as `@local` and all others over SSH)
- `group_data/` — shared defaults (`all.py`), workstation settings (`workstations.py`), and server settings (`servers.py`)
- `deploy.py` — main entrypoint: includes `tasks/` based on `host.groups`
- `tasks/` — runnable pyinfra tasks (`system.py`, `shell.py`, `ssh.py`, `network.py`, `desktop/`, `server/`)
- `templates/` — config files & `.j2` templates applied with pyinfra's built-in `files.template()` / `files.put()`
- `files/` — static asset bundles (COSMIC themes under `files/cosmic-themes/`)
- `operations/` — custom pyinfra `@operation`, `FactBase`, `@deploy` helpers, and `secrets.py` (reads `<scheme>://<path>` secret URIs on the control host and powers `just secrets`)
- `justfile` — shortcuts for running full deploys, single tasks, dry runs, secret login, and inventory inspection
- `scripts/` — bootstrap scripts for control host (`host.sh`) and nodes (`node.sh`)
- `docs/` — documentation and agent conventions

## Host

Bootstrap the control host (installs `uv`, `just`, and Tailscale, syncs this repo, and installs project dependencies; requires `sudo`):

```sh
curl -fsSL https://raw.githubusercontent.com/yankli0/dotfiles/main/scripts/host.sh | bash
```

Preview (`--dry`) and apply configuration to all hosts:

```sh
cd ~/.config/dotfiles-repo
just dry        # preview all hosts
just run        # apply all hosts
```

Common `just` usage (`just <dry|run> [host] [task]`):

```sh
just dry @local                  # preview local machine
just run @local                  # apply local machine
just dry geko                    # preview a specific host or group
just run geko                    # apply to a specific host or group
just dry @local desktop          # preview tasks/desktop/deploy.py
just run @local desktop/cosmic   # apply a single sub-task
just dry geko server/backup      # preview server backup task
just secrets                     # log in to interactive secret backends
just inventory                   # inspect resolved host data
```

## Add a new device

### Step 1: Register the device

Add the machine to `workstations` or `servers` in `inventory.py` with its `machine_name` and any per-host overrides (group defaults live in `group_data/`).

### Step 2: Connect the new machine to Tailscale

Run on the new Fedora machine:

```sh
curl -fsSL https://raw.githubusercontent.com/yankli0/dotfiles/main/scripts/node.sh | bash
sudo tailscale up --ssh --hostname=<name>
```

*(If not using Tailscale SSH, run `sudo tailscale up --hostname=<name>`, enable `sshd`, and copy your SSH key with `ssh-copy-id <name>`.)*

### Step 3: Provision from the control host

Verify SSH (`ssh <name> true`), then preview and apply:

```sh
cd ~/.config/dotfiles-repo
just dry <name>
just run <name>
```

### Step 4: Post-deploy (optional)

- **Shell / Desktop (`workstations`):** log out and back in so `zsh`, `SSH_AUTH_SOCK`, and Flatpak apps take effect.
- **COSMIC Theme (`desktop.cosmic.theme`):** open **COSMIC Settings → Desktop → Appearance** and select the installed theme bundle.
- **Bitwarden SSH Agent (`workstations`, `tasks/ssh.py`):** open Bitwarden (`com.bitwarden.desktop`), sign in, and enable **Settings → Enable SSH Agent**. Workstation helper only — does not provide secrets to dotfiles.
- **Bitwarden Secrets Manager SDK (`operations/secrets.py`):** resolves `bws://...` secrets on the control host for any target machine during deploys — set `BWS_ACCESS_TOKEN` (and `BWS_ORGANIZATION_ID` when referencing secrets by key name like `bws://restic_password`).
- **Syncthing:** open `http://127.0.0.1:8384` locally, or `https://<name>.<tailnet>.ts.net:8384` for any host (exposed automatically via `tailscale serve`).
  - **Security:** set a GUI username & password in **Settings → GUI** — `insecure-skip-host-check` + Tailscale Serve leave the GUI unauthenticated to tailnet peers and vulnerable to local DNS rebinding until GUI auth is enabled.
  - *(For Tailscale/LAN-only syncing: disable Global Discovery & Relaying in Settings → Connections, and set peer addresses to `tcp://<name>:22000, quic://<name>:22000, dynamic`.)*
- **Restic backups (`servers`):** `rclone.conf` and the Restic password are pushed automatically from Bitwarden Secrets Manager (`bws://rclone_gdrive_config` and `bws://restic_password`), and the repo is initialized automatically. To trigger a manual test run on `geko`:
  ```sh
  systemctl --user start restic-backup.service
  ```
