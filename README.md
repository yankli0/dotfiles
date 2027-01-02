# Dotfiles

## Setup

Review [host.sh](scripts/host.sh), then run it on the computer you deploy from.

```sh
curl -fsSL https://raw.githubusercontent.com/yankli0/dotfiles/main/scripts/host.sh | bash
cd ~/.config/dotfiles-repo
just inventory
just tasks
```

Add your machine to [inventory.py](inventory.py) if needed. Replace `brisingamen`
and `geko` below with your inventory names. Back up local edits to managed files.

## Local machine

If the hostname differs, select the machine explicitly. The full deployment sets its hostname.

```sh
just dry-local brisingamen
just local brisingamen
```

Once the hostname matches, use `@local`. Omit the task to deploy everything for that machine.

```sh
just dry @local
just run @local
just run @local desktop/editors
```

## Remote machine

If you need Tailscale SSH, review [node.sh](scripts/node.sh) and run these commands on the remote machine.

```sh
curl -fsSL https://raw.githubusercontent.com/yankli0/dotfiles/main/scripts/node.sh | bash
sudo tailscale up --ssh --hostname=geko
```

From the deployment computer, verify SSH and run a task.

```sh
ssh geko true
just dry geko shell
just run geko shell
```

`just dry` connects to the target and may read secrets. Use `just --dry-run run geko shell`
to print the command offline.

## Syncthing

1. Check `sudo tailscale serve status` on the target. Remove any old route pointing directly at Syncthing before continuing.
2. Run `just run @local network`. Sign in with `sudo tailscale up` if needed.
3. Open [Syncthing](http://127.0.0.1:8384) on the target and set a username and password under **Settings → GUI**.
4. Enable tailnet HTTPS, restrict access, then rerun the network task. Verify that `https://<name>.<tailnet>.ts.net:8384` requires login.

## Server backups

Review [backup settings](group_data/servers.py). Set `BWS_ACCESS_TOKEN` on the deployment
computer and `BWS_ORGANIZATION_ID` if using secret names.

**New repository only** — confirm the destination is empty before running
`just run geko server/backup-init` once. Never use initialization to fix access errors.

Enable scheduled backups for an existing or newly initialized repository.

```sh
just run geko server/backup
ssh geko systemctl --user list-timers restic-backup.timer
```
