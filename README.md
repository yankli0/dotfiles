# Dotfiles

Provision Fedora workstations and servers from a local checkout with pyinfra.
The machine whose short hostname matches an inventory entry becomes `@local`.
Other hosts use SSH. Set up connectivity, accounts and interactive logins yourself.

## Setup

On the control host, inspect [the bootstrap script](scripts/host.sh) before running it.
It installs Git, uv, just and Tailscale, clones or updates this checkout and runs `uv sync`.

```sh
curl -fsSL https://raw.githubusercontent.com/yankli0/dotfiles/main/scripts/host.sh | bash
cd ~/.config/dotfiles-repo
just inventory
```

Add machines to `workstations` or `servers` in `inventory.py`. Use the intended hostname
as `machine_name` and keep application overrides under `desktop.cosmic` and
`desktop.ghostty`. Select the installed theme in COSMIC Settings after deploying.

For a new remote node, inspect [the node script](scripts/node.sh), then run on the node:

```sh
curl -fsSL https://raw.githubusercontent.com/yankli0/dotfiles/main/scripts/node.sh | bash
sudo tailscale up --ssh --hostname=<name>
```

Replace `<name>` with the inventory name. For ordinary SSH, omit `--ssh` and arrange
access independently. Verify connectivity from the controller with `ssh <name> true`.
Targets need Python 3, sudo and a working user systemd session for user services.

## Deploy

`just dry [host] [task]` previews changes. It connects to targets, reads facts and
may fetch required credentials. Execution-time conditions can change the final
operation list. `just run` applies changes. Omitting the host selects **all hosts**.

```sh
just dry @local
just run @local desktop
just run @local desktop/editors
just run @local desktop/ghostty
just dry geko server/backup
just run geko server/backup
```

The full deployment runs `system`, `shell`, `network`, then the applicable group
tasks. Each nested task can run directly. Desktop tasks expect workstation data.
The editors task installs VS Code and Zed, Ghostty uses its own theme setting,
and both COSMIC and apps ensure Flatpak is available. The shell task installs Zsh
and its plugins. Run system for mise-managed tools, then start a new login session.
Mise trusts its global configuration by default. If the file is ignored, review
`mise config ls --json` and your ignore settings before retrying.

Packages and Flatpaks are additive. Removing a list entry leaves existing software
installed. Managed files, including `~/.zshrc`, are replaced on drift. Put personal
Zsh extensions in `~/.config/zsh/conf.d/*.zsh`. Back up local edits before deploying.

## Syncthing and Tailscale

**On existing machines**, first inspect `sudo tailscale serve status`. If the HTTPS
root on port 8384 points directly at Syncthing, remove only that legacy handler
with `sudo tailscale serve --https=8384 --set-path=/ off`. Verify the result.
Leave unrelated routes alone. Review any existing Funnel exposure separately.
Skipping publication does not remove previously configured routes.

1. Run the network task to install Syncthing, Caddy and Tailscale. Complete
   `sudo tailscale up` manually if needed. If Syncthing is still initializing,
   wait for its user service to start and retry.
2. Open `http://127.0.0.1:8384` locally. For a remote node, use
   `ssh -L 18385:127.0.0.1:8384 <name>` and open `http://127.0.0.1:18385`.
   Set a GUI username and password under Settings → GUI. Keep local HTTP enabled.
3. Enable HTTPS for the tailnet and restrict access with tailnet policy.
   Rerun `just run <name> network`. Verify that a private browser session requires
   login at `https://<name>.<tailnet>.ts.net:8384`.

The GUI stays on loopback with host validation enabled. A dedicated user service
runs Caddy on 127.0.0.1:18384 and rewrites the upstream Host header. Serve handles
HTTPS. Before publishing, provisioning checks credentials and anonymous access.
Caddy probes Syncthing's protected `/meta.js` without credentials on each request.
If GUI authentication is removed, new requests receive HTTP 503. The route itself
remains configured. Keep GUI authentication enabled. Before removing it, withdraw
the route and disable the proxy. The firewall rule permits Syncthing sync traffic.
Discovery, relaying and peer selection remain under your control.

## Backups

The two tasks share tool and credential setup. Keeping initialization separate
lets you create a repository without starting the timer, and keeps `restic init`
out of every routine deployment.

Both backup tasks require `restic_backup` in server data. Set `BWS_ACCESS_TOKEN`
in the controller environment using your normal secure workflow. Also set
`BWS_ORGANIZATION_ID` for exact key names. A UUID bypasses organization listing
and disambiguates duplicate keys. The Bitwarden Secrets Manager SDK authenticates
on demand and caches results in memory. Keep credentials out of inventory, command
arguments and source control. Backup tasks reject `--diff` to prevent secret disclosure.

- **Existing repository** — run `just run geko server/backup` directly. This installs
  tools, writes the password file with mode 0600, seeds a missing rclone config,
  enables lingering and starts the persistent user timer. It never initializes a
  repository. Check `systemctl --user list-timers restic-backup.timer` on the node.
- **New repository only** — confirm the configured remote and destination are empty
  and intended for a new repository. Run `just run geko server/backup-init` once,
  then the routine backup task. Initialization prepares credentials and skips
  accessible existing repositories. It runs `restic init` only when Restic reports
  exit code 10 (missing repository). Other errors stop the task.
  Neither routine provisioning nor a dry run probes the repository.
- **Access failure** — verify the password, remote path, OAuth authorization and
  connectivity. Preserve the existing rclone file, which may contain newer tokens.
  Never run initialization to troubleshoot access. Review
  `journalctl --user -u restic-backup.service` on the node.

The existing Google Drive destination backs up `~/core` daily and retains seven
daily, four weekly and six monthly snapshots. Successful backups run the existing
forget/prune policy. A persistent timer may catch up after downtime.

## One-time cleanup of old SSH agent settings

Inspect these files and compare their contents with the old managed settings.
Move only confirmed generated files to a private backup directory outside the
configuration trees. If a file contains personal edits, remove only the old
socket assignment or IdentityAgent block.

- `~/.config/environment.d/90-ssh-agent.conf`
- `~/.config/zsh/conf.d/10-ssh-agent.zsh`
- `~/.ssh/config.d/10-ssh-agent.conf`

Leave `~/.ssh/config`, its Include directive, other snippets, keys and directories
intact. Log out and back in. Check access in a second session before closing an
existing remote connection. No automatic cleanup or application removal runs.

## Development

Tasks call pyinfra operations directly for packages, files and services.
For Flatpak, use `from operations import flatpak`. The local `flatpak.packages()`
extends pyinfra's package operation with `refs=`, a mapping of application IDs
to .flatpakref URLs. Put each ID in either `flatpak_apps` or `flatpak_refs`.
The desktop task sets `user=True` for both sources. Only ordinary IDs use Flathub.
The standalone `flatpak.remote()` and `flatpak.ref()` calls remain available.

See [AGENTS.md](AGENTS.md) for layer boundaries and naming. Run `just check` for
Ruff lint, ty and formatting verification. Use `just --dry-run run @local desktop`
to inspect recipe expansion without connecting to a machine.
