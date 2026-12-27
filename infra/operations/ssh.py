import io

from pyinfra import host
from pyinfra.api import deploy
from pyinfra.facts.files import FileContents
from pyinfra.operations import dnf, files, systemd

from infra.operations.curl import install_script
from infra.utils.paths import expand_home

SSH_CONFIG_INCLUDE = "Include config.d/*.conf"


def _install_proton_pass() -> None:
    dnf.packages(name="Install jq", packages=["jq"], _sudo=True)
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
    ssh_dir = expand_home("~/.ssh")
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


@deploy("Configure SSH agent provider")
def configure_agent(source: str = "system"):
    """Install and enable the configured SSH agent provider, disabling inactive ones."""
    for name, provider in PROVIDERS.items():
        active = name == source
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
