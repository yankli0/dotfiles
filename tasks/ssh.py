from pyinfra import host
from pyinfra.facts.server import Home, User, Users
from pyinfra.operations import dnf, files, systemd

from operations.curl import install_script

PROTON_PASS_SERVICE = "proton-pass-ssh-agent.service"

home = host.get_fact(Home)
user = host.get_fact(User)
uid = host.get_fact(Users)[user]["uid"]
systemd_env = {
    "XDG_RUNTIME_DIR": f"/run/user/{uid}",
    "DBUS_SESSION_BUS_ADDRESS": f"unix:path=/run/user/{uid}/bus",
}


def configure_system() -> None:
    """Use the default OS/desktop SSH agent (chezmoi clears external agent files)."""
    systemd.service(
        name="Disable Proton Pass SSH agent service",
        service=PROTON_PASS_SERVICE,
        running=False,
        enabled=False,
        daemon_reload=True,
        user_mode=True,
        _env=systemd_env,
        _ignore_errors=True,
    )


def configure_proton_pass() -> None:
    """Install pass-cli and enable the Proton Pass SSH agent user service."""
    dnf.packages(name="Install jq", packages=["jq"], _sudo=True)
    install_script(
        name="Install Proton Pass CLI",
        url="https://proton.me/download/pass-cli/install.sh",
        creates="~/.local/bin/pass-cli",
        shell="bash",
        env='PROTON_PASS_CLI_INSTALL_DIR="$HOME/.local/bin"',
    )
    files.file(
        name="Ensure ~/.ssh/config exists",
        path=f"{home}/.ssh/config",
        mode="600",
    )
    files.line(
        name="Include ~/.ssh/config.d/*.conf",
        path=f"{home}/.ssh/config",
        line="Include config.d/*.conf",
        ensure_newline=True,
    )
    systemd.service(
        name="Enable Proton Pass SSH agent service",
        service=PROTON_PASS_SERVICE,
        running=None,
        enabled=True,
        daemon_reload=True,
        user_mode=True,
        _env=systemd_env,
    )
    systemd.service(
        name="Restart Proton Pass SSH agent service",
        service=PROTON_PASS_SERVICE,
        running=True,
        restarted=True,
        user_mode=True,
        _env=systemd_env,
        _ignore_errors=True,
    )


SSH_AGENT_PROVIDERS = {
    "system": configure_system,
    "proton_pass": configure_proton_pass,
}

source = host.data.get("ssh_agent", {"source": "system"}).get("source", "system")
provider = SSH_AGENT_PROVIDERS.get(source)
if provider is None:
    raise ValueError(f"Unsupported ssh_agent source: {source!r}")

provider()
