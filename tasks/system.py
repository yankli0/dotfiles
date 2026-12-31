from pyinfra import host
from pyinfra.operations import dnf, git, server

from operations import mise

server.hostname(
    name=f"Set machine hostname to {host.data.machine_name}",
    hostname=host.data.machine_name,
    _sudo=True,
)

dnf.packages(
    name="Install system packages",
    packages=host.data.system_packages,
    _sudo=True,
)

for key, value in host.data.git_config.items():
    git.config(name=f"Set Git {key}", key=key, value=value)

mise.install()
mise.configure()
