from pyinfra import host
from pyinfra.facts.server import Home
from pyinfra.operations import files, git, server

from operations.chezmoi import apply as chezmoi_apply
from operations.chezmoi import install as chezmoi_install

home = host.get_fact(Home)
dotfiles_dir = host.data.dotfiles_repo_dir.replace("~/", f"{home}/", 1)

files.directory(
    name="Create the shared config directory",
    path=host.data.system_config_dir,
)

machine_name = host.data.get("machine_name")
server.hostname(
    name=f"Set machine hostname to {machine_name}",
    hostname=machine_name,
    _sudo=True,
)

git.repo(
    name="Sync dotfiles repository",
    src=host.data.dotfiles_repo,
    dest=dotfiles_dir,
    pull=host.data.dotfiles_repo_pull,
)

chezmoi_install(name="Install chezmoi")

ssh_agent = host.data.get("ssh_agent", {"source": "system"})
chezmoi_apply(
    name="Apply repository chezmoi files",
    source_path=f"{dotfiles_dir}/chezmoi",
    data={
        "ssh_agent": {
            "source": ssh_agent.get("source", "system"),
            "vault": ssh_agent.get("vault", ""),
            "keyring": ssh_agent.get("keyring", "dbus"),
        },
    },
)
