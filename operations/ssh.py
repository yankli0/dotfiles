import io

from pyinfra import host
from pyinfra.api import deploy
from pyinfra.facts.files import FileContents
from pyinfra.facts.server import Home
from pyinfra.operations import files

SSH_CONFIG_INCLUDE = "Include config.d/*.conf"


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


@deploy("Configure SSH agents")
def configure_agents(agents: list[dict]):
    """Wire SSH_AUTH_SOCK and IdentityAgent config files for the active SSH agent sockets."""
    home = host.get_fact(Home)
    if not home:
        raise RuntimeError("Could not determine remote home directory")

    env_conf = f"{home}/.config/environment.d/90-ssh-agent.conf"
    zsh_conf = f"{home}/.config/zsh/conf.d/10-ssh-agent.zsh"
    ssh_conf = f"{home}/.ssh/config.d/10-ssh-agent.conf"

    if not agents:
        files.file(name="Remove SSH agent config", path=ssh_conf, present=False)
        files.file(name="Remove SSH_AUTH_SOCK (environment.d)", path=env_conf, present=False)
        files.file(name="Remove SSH_AUTH_SOCK (zsh)", path=zsh_conf, present=False)
        return

    files.directory(
        name="Ensure ~/.ssh/config.d directory", path=f"{home}/.ssh/config.d", mode="700"
    )
    files.template(
        name="Render SSH agent config",
        src="templates/ssh/10-ssh-agent.conf.j2",
        dest=ssh_conf,
        mode="600",
        agents=agents,
    )
    files.template(
        name="Render SSH_AUTH_SOCK (environment.d)",
        src="templates/ssh/90-ssh-agent.conf.j2",
        dest=env_conf,
        create_remote_dir=True,
        agents=agents,
    )
    files.template(
        name="Render SSH_AUTH_SOCK (zsh)",
        src="templates/ssh/10-ssh-agent.zsh.j2",
        dest=zsh_conf,
        create_remote_dir=True,
        agents=agents,
    )
