# Dotfiles

## Setup

Review [host.sh](scripts/host.sh), then run it on the deployment computer.

```sh
curl -fsSL https://raw.githubusercontent.com/yankli0/dotfiles/main/scripts/host.sh | bash
cd ~/.config/dotfiles-repo
just check
```

Add the machine to [inventory.py](inventory.py) if needed.

## Run locally

Use `just dry <target> [file]` to preview and `just run <target> [file]` to apply.
Omit the file for a full deployment. Previews connect to the target and may
read secrets. Use `just check` for offline checks.

```sh
just dry @local
just run @local
just run @local tasks/desktop/editors.py
```

If the current hostname differs from the inventory name, pass `--hostname`.
Only a full local run changes the hostname.

```sh
just dry @local --hostname brisingamen
just run @local --hostname brisingamen
just run @local tasks/desktop/cosmic.py --hostname brisingamen
```

## Run over SSH

If the target needs SSH setup, review [node.sh](scripts/node.sh) and run it
on the target.

```sh
curl -fsSL https://raw.githubusercontent.com/yankli0/dotfiles/main/scripts/node.sh | bash
sudo tailscale up --ssh --hostname=geko
```

From the deployment computer, use the inventory name.

```sh
ssh geko true
just dry geko tasks/shell.py
just run geko tasks/shell.py
```

## Existing machines

Before the first deployment, review any existing [Syncthing proxy and Serve
routes](files/syncthing/README.md#existing-installations). Deployments leave
them in place.

For each user who received the old GitHub push rewrite, run this once on
that machine. It removes only the original HTTPS value and preserves other
rewrites. Git returns status 5 if there is no match.

```sh
git config --global --fixed-value --unset-all 'url.git@github.com:.pushInsteadOf' 'https://github.com/'
```

## Server tasks

Run `just run geko tasks/system.py` before standalone user services so they
continue after logout. A [full deployment](deploy.py) already does this.
Create the Restic repository manually and provide Bitwarden access before
running the backup task or a full server deployment.

```sh
just dry geko tasks/server/backup.py
just run geko tasks/server/backup.py
```

## Syncthing

Run `just run geko tasks/tailscale.py`, sign in to Tailscale manually, then
run `just run geko tasks/syncthing.py`. Keep the
Syncthing GUI on `127.0.0.1:8384` with host checks enabled. Set a GUI username
and password, pair devices and select folders manually. For initial setup
over SSH, run `ssh -N -L 18385:127.0.0.1:8384 geko` and open
`http://127.0.0.1:18385` on your workstation.

Deployments leave existing proxies and Serve routes untouched. See
[private HTTPS setup and migration](files/syncthing/README.md) to keep or
retire permanent web access.
