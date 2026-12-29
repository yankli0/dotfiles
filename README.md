# Dotfiles

Fedora (`dnf`) machine provisioning with `pyinfra` (`inventory.py`, `deploy.py`, `modules/`, `ops/`) and collected per-module user dotfiles with `chezmoi` (`modules/<name>/dotfiles/`, merged into `build/<machine>/` at deploy time).

All provisioning — pyinfra modules, COSMIC theme bundles, and `chezmoi` templates — runs directly from your local checkout (applied directly on `@local` and synced over SSH to remote hosts).

> **Note:** Package and Flatpak lists are additive — removing an entry from `group_data/` stops installing it on new machines, but does not uninstall it from existing ones.

## Layout

- `inventory.py` — pyinfra inventory (`workstations` / `servers`), each machine's `modules`, and per-host overrides
- `deploy.py` — entry point: validates settings (`module_data()`), collects and applies dotfiles (`collect_dotfiles()` + `sync_and_apply()`), then runs each host's `@deploy` module
- `check.py` — local verification (`just check`): validates every host's settings and applies its collected dotfiles into a temporary home (requires `chezmoi` on `PATH`)
- `group_data/` — shared defaults (`all.py`), workstation settings (`workstations.py`), and server settings (`servers.py`)
- `modules/` — concrete module packages (`system/`, `shell/`, `ssh/`, `network/`, `desktop/`, `server/`), each with `schema.py` and optional `deploy.py`, `dotfiles/`, `tasks/`, and `assets/`
- `ops/` — pyinfra operations and facts (check the host, then change it)
- `core/` — plain Python that runs only on your machine: `collect.py` (merges `dotfiles/` into `build/<machine>/`) and `schema.py` (pydantic validation)
- `build/` — generated per-machine collected chezmoi source directories (gitignored; edit files in `modules/`, never in `build/`)
- `justfile` — shortcuts for running full deploys, single modules, dry runs, checks, and inventory inspection
- `scripts/` — bootstrap scripts for control host (`host.sh`) and nodes (`node.sh`)
- `docs/` — documentation and agent conventions

## How a run works

```
inventory.py + group_data/
        │
   module_data()        validates every picked module's Settings (pydantic STRICT)
        │
   collect_dotfiles()   merges picked modules' dotfiles/ into build/<machine>/
        │
   sync_and_apply()     uploads build/<machine>/ to chezmoi_source_dir and runs chezmoi apply
        │
   module deploys       runs each module's apply() in the order listed for the host
```

## Modules

Every module follows the same shape; only `schema.py` is required:

```
modules/<name>/
  schema.py      what settings it expects (required)
  deploy.py      what it installs and runs (optional)
  dotfiles/      chezmoi source files & .tmpl templates (optional)
  assets/        other files used by deploy.py, e.g. themes/fonts (optional)
```

| Module | Kind | Required settings | Optional settings |
| --- | --- | --- | --- |
| `system` | both | `machine_name`, `system_packages`, `git_config` | |
| `shell` | both | `default_shell`, `shell_apps`, `shell_tools` | |
| `ssh` | both | `extra_ssh_agents` | `vault`, `host` per agent |
| `network` | pyinfra | | `tailscale_serve` |
| `desktop` | both | `desktop.ghostty`, `flatpak_apps` | `desktop.cosmic` |
| `server` | pyinfra | | `restic_backup` |

List `system` first and `shell` early in a host's `modules`: later modules may depend on their tools.

### Adding a module

- **pyinfra only:** create `modules/<name>/schema.py` with `class Settings(TypedDict)` and `modules/<name>/deploy.py` with `@deploy(...) def apply()`, register it in `MODULES` in `deploy.py`, add its settings to `group_data/` or `inventory.py`, and add `"<name>"` to a host's `modules`.
- **Dotfiles only:** create `modules/<name>/schema.py` (with `pass` if it expects no settings) and put chezmoi files in `modules/<name>/dotfiles/`. No `deploy.py` needed.
- **Both:** add `schema.py`, `deploy.py`, and `dotfiles/`. Put `@with_config(STRICT)` (from `core.schema`) on every nested `TypedDict`, and wrap optional keys in `NotRequired[...]`.

### Limits

- A misspelled optional top-level setting (e.g. `restic_bakup`) is not detected because it looks like an unrelated host variable.
- Unpicking a module leaves its previously created files and installed packages on the machine.
- `chezmoi` may prompt before overwriting a file edited by hand, which can fail over SSH.
- `just run <host> <module>` runs only that module's operations, but still applies all of the host's collected dotfiles.

## Host

Bootstrap the control host (installs `uv`, `just`, and Tailscale, syncs this repo, and installs project dependencies; requires `sudo`):

```sh
curl -fsSL https://raw.githubusercontent.com/yankli0/dotfiles/main/scripts/host.sh | bash
```

Preview (`--dry`) and apply configuration to all hosts:

```sh
cd ~/.config/dotfiles-repo
just check      # validate settings and test-apply dotfiles locally
just dry        # preview all hosts
just run        # apply all hosts
```

Common `just` usage (`just <dry|run> [host] [module]`):

```sh
just dry @local            # preview local machine
just run @local            # apply local machine
just dry geko              # preview a specific host or group
just run geko              # apply to a specific host or group
just dry @local desktop    # preview a single module on a host
just run @local desktop    # apply a single module on a host
just check                 # validate settings and test-apply dotfiles for all hosts
just inventory             # inspect resolved host data
```

## Add a new device

### Step 1: Register the device

Add the machine to `workstations` or `servers` in `inventory.py` with its `machine_name`, `modules`, and any per-host overrides (group defaults live in `group_data/`).

### Step 2: Connect the new machine to Tailscale

Run on the new Fedora machine:

```sh
curl -fsSL https://raw.githubusercontent.com/yankli0/dotfiles/main/scripts/node.sh | bash
sudo tailscale up --ssh --hostname=<name>
```

*(If not using Tailscale SSH, run `sudo tailscale up --hostname=<name>`, enable `sshd`, and copy your SSH key with `ssh-copy-id <name>`.)*

### Step 3: Provision from the control host

Verify SSH (`ssh <name> true`), then validate, preview, and apply:

```sh
cd ~/.config/dotfiles-repo
just check
just dry <name>
just run <name>
```

### Step 4: Post-deploy (optional)

- **Shell / Desktop (`workstations`):** log out and back in so `zsh`, `SSH_AUTH_SOCK`, and Flatpak apps take effect.
- **COSMIC Theme (`desktop.cosmic.theme`):** open **COSMIC Settings → Desktop → Appearance** and select the installed theme bundle.
- **Proton Pass (`extra_ssh_agents` with `proton_pass`):** run `pass-cli login` on the new machine (with desktop keyring unlocked); `proton-pass-ssh-agent.path` starts the SSH agent automatically.
- **Syncthing:** open `http://127.0.0.1:8384` locally, or `https://<name>.<tailnet>.ts.net:8384` for any host (exposed automatically via `tailscale serve`).
  - **Security:** set a GUI username & password in **Settings → GUI** — `insecure-skip-host-check` + Tailscale Serve leave the GUI unauthenticated to tailnet peers and vulnerable to local DNS rebinding until GUI auth is enabled.
  - *(For Tailscale/LAN-only syncing: disable Global Discovery & Relaying in Settings → Connections, and set peer addresses to `tcp://<name>:22000, quic://<name>:22000, dynamic`.)*
- **Restic backups (`servers`):** `rclone.conf` and the Restic password are pushed automatically from Proton Pass (`Dotfiles/rclone-gdrive` and `Dotfiles/restic`), and the repo is initialized automatically. To trigger a manual test run on `geko`:
  ```sh
  systemctl --user start restic-backup.service
  ```
