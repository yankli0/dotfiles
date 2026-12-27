from pyinfra import host
from pyinfra.facts.files import File
from pyinfra.operations import git, server, systemd

from infra.operations.chezmoi import apply as chezmoi_apply
from infra.operations.chezmoi import install as chezmoi_install
from infra.utils.paths import expand_home

dotfiles_dir = expand_home(host.data.dotfiles_repo_dir)

machine_name = host.data.get("machine_name")
if machine_name:
    server.hostname(
        name=f"Set machine hostname to {machine_name}",
        hostname=machine_name,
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
)

chezmoi_install()
chezmoi_apply(
    name="Apply repository chezmoi files",
    source_path=f"{dotfiles_dir}/chezmoi",
    data={
        "ssh_agent": host.data.ssh_agent,
        "desktop": {"ghostty_theme": (host.data.desktop or {}).get("ghostty_theme", "")},
    },
)
