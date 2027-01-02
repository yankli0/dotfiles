# Dotfiles

## Setup

Review [host.sh](scripts/host.sh), then run it on the deployment computer.

```sh
curl -fsSL https://raw.githubusercontent.com/yankli0/dotfiles/main/scripts/host.sh | bash
cd ~/.config/dotfiles-repo
just inventory
just tasks
just check
```

Add the machine to [inventory.py](inventory.py) if needed.

## Run locally

Use `just dry <target> [task]` to preview and `just run <target> [task]` to apply.
Omit the task for a full deployment. Previews connect to the target and may
read secrets. Use `just check` for offline checks.

To pass pyinfra flags, specify the task before `--`. For a full deployment,
use `deploy`, as in `just dry geko deploy -- -v`.

```sh
just dry @local
just run @local
just run @local desktop/editors
```

If the current hostname differs from the inventory name, pass `--hostname`.
Only a full local run changes the hostname.

```sh
just dry @local --hostname brisingamen
just run @local --hostname brisingamen
just run @local desktop/cosmic --hostname brisingamen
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
just dry geko shell
just run geko shell
```
