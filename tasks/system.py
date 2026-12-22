import shlex

from pyinfra import host
from pyinfra.facts.files import File
from pyinfra.facts.server import User
from pyinfra.operations import files, git, server, systemd

from operations.chezmoi import apply as chezmoi_apply
from operations.chezmoi import install as chezmoi_install
from operations.paths import expand_home

system_config_dir = expand_home(host.data.system_config_dir)
dotfiles_dir = expand_home(host.data.dotfiles_repo_dir)

files.directory(
    name="Create the shared config directory",
    path=system_config_dir,
)

machine_name = host.data.get("machine_name")
if machine_name:
    server.hostname(
        name=f"Set machine hostname to {machine_name}",
        hostname=machine_name,
        _sudo=True,
    )

user = host.get_fact(User)
if host.data.get("linger") and not host.get_fact(File, f"/var/lib/systemd/linger/{user}"):
    server.shell(
        name=f"Enable systemd lingering for {user}",
        commands=[f"loginctl enable-linger {shlex.quote(user)}"],
        _sudo=True,
    )

if host.get_fact(File, "/usr/lib/systemd/user/oo7-daemon.service"):
    systemd.service(
        name="Enable and start oo7-daemon secret service",
        service="oo7-daemon.service",
        running=True,
        enabled=True,
        user_mode=True,
    )

git.repo(
    name="Sync dotfiles repository",
    src=host.data.dotfiles_repo,
    dest=dotfiles_dir,
    pull=host.data.dotfiles_repo_pull,
)

chezmoi_install(name="Install chezmoi")

ssh_agent = host.data.get("ssh_agent", {"source": "system"})
source = ssh_agent.get("source", "system")
if source not in {"system", "proton_pass"}:
    raise ValueError(f"Unsupported ssh_agent source: {source!r}")

chezmoi_apply(
    name="Apply repository chezmoi files",
    source_path=f"{dotfiles_dir}/chezmoi",
    data={
        "ssh_agent": {
            "source": source,
            "vault": ssh_agent.get("vault", ""),
            "keyring": ssh_agent.get("keyring", "dbus"),
        },
    },
)
