from pyinfra import host
from pyinfra.facts.files import File
from pyinfra.operations import systemd

from infra.operations.ssh import configure_agent, ensure_config_include

# Secret keyring service used by desktop SSH agent providers (e.g. Proton Pass)
systemd.service(
    name="Enable and start oo7-daemon secret service",
    service="oo7-daemon.service",
    running=True,
    enabled=True,
    user_mode=True,
    _if=lambda: bool(host.get_fact(File, "/usr/lib/systemd/user/oo7-daemon.service")),
)

ensure_config_include()
configure_agent(source=host.data.ssh_agent.get("source", "system"))
