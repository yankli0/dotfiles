from pyinfra import host
from pyinfra.api import deploy
from pyinfra.facts.files import File
from pyinfra.operations import systemd

from core.operations.ssh import configure_agents, ensure_config_include


@deploy("SSH")
def apply():
    systemd.service(
        name="Enable and start oo7-daemon secret service",
        service="oo7-daemon.service",
        running=True,
        enabled=True,
        user_mode=True,
        _if=lambda: bool(host.get_fact(File, "/usr/lib/systemd/user/oo7-daemon.service")),
    )

    ensure_config_include()
    configure_agents(agents=host.data.extra_ssh_agents)
