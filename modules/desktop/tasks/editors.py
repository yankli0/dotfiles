from pyinfra.api import deploy
from pyinfra.operations import dnf

from core.operations.curl import install_script


@deploy("Editors")
def apply():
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
        packages=["code"],
        _sudo=True,
    )

    install_script(
        name="Install Zed with the official installer",
        url="https://zed.dev/install.sh",
        creates="~/.local/zed.app/bin/zed",
        binary="zed",
    )
