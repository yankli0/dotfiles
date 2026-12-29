import io

from pyinfra import host
from pyinfra.api import deploy
from pyinfra.facts.files import FileContents
from pyinfra.facts.server import Home
from pyinfra.operations import files, systemd

from core.operations.curl import install_script

SSH_CONFIG_INCLUDE = "Include config.d/*.conf"


def _install_proton_pass() -> None:
    install_script(
        name="Install Proton Pass CLI",
        url="https://proton.me/download/pass-cli/install.sh",
        creates="~/.local/bin/pass-cli",
        binary="pass-cli",
        shell="bash",
        env='PROTON_PASS_CLI_INSTALL_DIR="$HOME/.local/bin"',
    )


# System SSH agent is the default; additional providers can be enabled on any host.
PROVIDERS = {
    "proton_pass": {
        "units": ("proton-pass-ssh-agent.path", "proton-pass-ssh-agent.service"),
        "install": _install_proton_pass,
    },
}


@deploy("Ensure SSH config include")
def ensure_config_include(include_line: str = SSH_CONFIG_INCLUDE):
    """Ensure ~/.ssh exists and Include sits at the top of ~/.ssh/config (first-match-wins)."""
    ssh_dir = f"{host.get_fact(Home)}/.ssh"
    config_path = f"{ssh_dir}/config"

    files.directory(name="Ensure ~/.ssh directory", path=ssh_dir, mode="700")

    lines = host.get_fact(FileContents, config_path) or []
    desired = [include_line, *(line for line in lines if line.strip() != include_line)]
    if lines == desired:
        files.file(name="Ensure ~/.ssh/config permissions", path=config_path, mode="600")
        return

    files.put(
        name=f"Prepend {include_line} to ~/.ssh/config",
        src=io.StringIO("\n".join(desired) + "\n"),
        dest=config_path,
        mode="600",
    )


@deploy("Configure SSH agent providers")
def configure_agents(agents: list[dict]):
    """Install and enable configured extra SSH agents, disabling inactive providers."""
    active_names = {agent["name"] for agent in agents}
    for name, provider in PROVIDERS.items():
        active = name in active_names
        if active:
            provider["install"]()
        for unit in provider["units"]:
            systemd.service(
                name=f"{'Enable and start' if active else 'Disable'} {unit}",
                service=unit,
                running=active,
                enabled=active,
                daemon_reload=True,
                user_mode=True,
                _ignore_errors=not active,
            )
