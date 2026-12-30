from pyinfra import host
from pyinfra.facts.server import Home, User
from pyinfra.operations import dnf, files, server

home = host.get_fact(Home)
shell = host.data.default_shell

dnf.packages(
    name="Install shell packages",
    packages=[
        shell["name"],
        *host.data.shell_apps,
        *host.data.shell_tools,
        *shell["plugins"],
    ],
    _sudo=True,
)

server.user(
    name=f"Set default shell to {shell['name']}",
    user=host.get_fact(User),
    shell=f"/usr/bin/{shell['name']}",
    _sudo=True,
)

files.template(
    name="Render ~/.zshrc",
    src="templates/zsh/zshrc.j2",
    dest=f"{home}/.zshrc",
)

for src, dest in [
    ("templates/fastfetch/config.jsonc", f"{home}/.config/fastfetch/config.jsonc"),
    ("templates/starship/starship.toml", f"{home}/.config/starship.toml"),
    ("templates/tmux/tmux.conf", f"{home}/.config/tmux/tmux.conf"),
]:
    files.put(
        name=f"Upload {src}",
        src=src,
        dest=dest,
        create_remote_dir=True,
    )
