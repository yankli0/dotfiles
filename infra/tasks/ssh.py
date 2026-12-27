from pyinfra import host

from infra.operations.ssh import configure_agent, ensure_config_include

ensure_config_include()
configure_agent(source=host.data.ssh_agent.get("source", "system"))
