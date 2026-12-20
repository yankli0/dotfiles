import io
from collections.abc import Callable
from dataclasses import dataclass

from pyinfra import host
from pyinfra.facts.files import FileContents
from pyinfra.facts.server import Home
from pyinfra.operations import dnf, files, systemd

from operations.curl import install_script

SSH_CONFIG_INCLUDE = "Include config.d/*.conf"


@dataclass(frozen=True)
class SshAgentProvider:
    units: tuple[str, ...] = ()
    install: Callable[[], None] | None = None


def ensure_ssh_config_include(path: str, include_line: str) -> None:
    """Keep Include at the top of ~/.ssh/config (OpenSSH is first-match-wins)."""
    lines = host.get_fact(FileContents, path) or []
    if lines and lines[0].strip() == include_line:
        files.file(name="Ensure ~/.ssh/config permissions", path=path, mode="600")
        return

    remaining = [line for line in lines if line.strip() != include_line]
    content = "\n".join([include_line, *remaining]) + "\n"
    files.put(
        name=f"Prepend {include_line} to ~/.ssh/config",
        src=io.StringIO(content),
        dest=path,
        mode="600",
    )


def install_proton_pass() -> None:
    dnf.packages(name="Install jq", packages=["jq"], _sudo=True)
    install_script(
        name="Install Proton Pass CLI",
        url="https://proton.me/download/pass-cli/install.sh",
        creates="~/.local/bin/pass-cli",
        shell="bash",
        env='PROTON_PASS_CLI_INSTALL_DIR="$HOME/.local/bin"',
    )


PROVIDERS: dict[str, SshAgentProvider] = {
    "system": SshAgentProvider(),
    "proton_pass": SshAgentProvider(
        units=("proton-pass-ssh-agent.path", "proton-pass-ssh-agent.service"),
        install=install_proton_pass,
    ),
}

home = host.get_fact(Home)
source = host.data.get("ssh_agent", {}).get("source", "system")
active = PROVIDERS.get(source)
if active is None:
    raise ValueError(f"Unsupported ssh_agent source: {source!r}")

ensure_ssh_config_include(f"{home}/.ssh/config", SSH_CONFIG_INCLUDE)

for name, provider in PROVIDERS.items():
    if name == source:
        continue
    for unit in provider.units:
        systemd.service(
            name=f"Disable {unit}",
            service=unit,
            running=False,
            enabled=False,
            daemon_reload=True,
            user_mode=True,
            _ignore_errors=True,
        )

if active.install:
    active.install()

for unit in active.units:
    systemd.service(
        name=f"Enable and restart {unit}",
        service=unit,
        running=True,
        restarted=True,
        enabled=True,
        daemon_reload=True,
        user_mode=True,
        _ignore_errors=True,
    )
