from pyinfra import host
from pyinfra.facts.server import Home, User
from pyinfra.operations import dnf, files, server

home = host.get_fact(Home)

# Shell packages and login shell
dnf.packages(
    name="Install shell packages",
    packages=host.data.shell_packages,
    _sudo=True,
)

server.user(
    name="Set default shell to zsh",
    user=host.get_fact(User),
    shell="/usr/bin/zsh",
    _sudo=True,
)

# User dotfiles
for src, dest in [
    ("files/zsh/zshrc", f"{home}/.zshrc"),
    ("files/fastfetch/config.jsonc", f"{home}/.config/fastfetch/config.jsonc"),
    ("files/starship/starship.toml", f"{home}/.config/starship.toml"),
    ("files/tmux/tmux.conf", f"{home}/.config/tmux/tmux.conf"),
]:
    files.put(
        name=f"Upload {src}",
        src=src,
        dest=dest,
        create_remote_dir=True,
    )
