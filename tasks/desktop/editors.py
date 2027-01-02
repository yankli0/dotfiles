from pyinfra import host
from pyinfra.facts.server import Home
from pyinfra.operations import dnf

from lib import curl

# Visual Studio Code
dnf.key(
    name="Import Microsoft package signing key",
    src="https://packages.microsoft.com/keys/microsoft.asc",
    _sudo=True,
)

dnf.repo(
    name="Add the Visual Studio Code repository",
    src="code",
    baseurl="https://packages.microsoft.com/yumrepos/vscode",
    description="Visual Studio Code",
    gpgkey="https://packages.microsoft.com/keys/microsoft.asc",
    _sudo=True,
)

dnf.packages(
    name="Install Visual Studio Code",
    packages=["code", "curl"],
    _sudo=True,
)

# Zed
curl.install(
    name="Install Zed with the official installer",
    url="https://zed.dev/install.sh",
    creates=f"{host.get_fact(Home)}/.local/zed.app/bin/zed",
    binary="zed",
)
