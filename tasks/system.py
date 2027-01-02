from pyinfra import host
from pyinfra.operations import dnf, git

dnf.packages(
    name="Install system packages",
    packages=host.data.system_packages,
    _sudo=True,
)

# Git defaults
for key, value in host.data.git_config.items():
    git.config(name=f"Set Git {key}", key=key, value=value)
