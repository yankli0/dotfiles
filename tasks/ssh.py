from pyinfra import host

from operations.ssh import configure_agents, ensure_config_include

ensure_config_include()
configure_agents(agents=host.data.get("ssh_agents") or [])
