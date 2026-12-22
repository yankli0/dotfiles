# Dotfiles

Fedora (`dnf`) machine provisioning with `pyinfra` and `chezmoi`.

## Host

Bootstrap the control host (installs `uv` and Tailscale, syncs this repo, and installs project dependencies; requires `sudo` for Tailscale):

```sh
curl -fsSL https://raw.githubusercontent.com/yankli0/dotfiles/main/scripts/host.sh | bash
```

Apply configuration to all hosts:

```sh
cd ~/.config/dotfiles-repo && uv run pyinfra inventory.py deploy.py --use-sudo-password --dry
```

## Add a new device

### Step 1: Register the device

Add the machine to `inventory.py` with its `machine_name`, `roles`, and any host overrides (e.g. `"linger": True` for headless servers, `"ssh_agent": {"source": "proton_pass", "vault": "Dotfiles"}` for Proton Pass SSH).

### Step 2: Connect the new machine to Tailscale

Run on the new Fedora machine:

```sh
curl -fsSL https://raw.githubusercontent.com/yankli0/dotfiles/main/scripts/node.sh | bash
sudo tailscale up --ssh --hostname=<name>
```

*(If not using Tailscale SSH, run `sudo tailscale up --hostname=<name>`, enable `sshd`, and copy your SSH key with `ssh-copy-id <name>`.)*

### Step 3: Provision from the control host

Verify SSH (`ssh <name> true`), then dry-run and apply:

```sh
cd ~/.config/dotfiles-repo
uv run pyinfra inventory.py deploy.py --limit <name> --use-sudo-password --dry
uv run pyinfra inventory.py deploy.py --limit <name> --use-sudo-password
```

### Step 4: Post-deploy (optional, based on roles)

- **Shell / Desktop (`shell`, `client`):** log out and back in so `zsh`, `SSH_AUTH_SOCK`, and Flatpak apps take effect.
- **COSMIC Theme (`desktop.type: cosmic`):** open **COSMIC Settings → Desktop → Appearance** and select the installed theme bundle.
- **Proton Pass (`ssh_agent: proton_pass`):** run `pass-cli login` on the new machine (with desktop keyring unlocked); `proton-pass-ssh-agent.path` starts the SSH agent automatically.
- **Syncthing (`sync`):** open `http://127.0.0.1:8384` in a browser to pair devices and share folders. For a headless host, tunnel the UI over SSH:

  ```sh
  ssh -L 8385:127.0.0.1:8384 <name>
  ```

  *(For Tailscale/LAN-only syncing: disable Global Discovery & Relaying in Settings → Connections, and set peer addresses to `tcp://<name>:22000, quic://<name>:22000, dynamic`.)*
