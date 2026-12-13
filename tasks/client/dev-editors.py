from pyinfra.operations import dnf, server

# Install vscode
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

# Install zed
server.shell(
    name="Install Zed with the official installer",
    commands=[
        (
            'if [ ! -x "$HOME/.local/zed.app/bin/zed" ]; then '
            "bash -o pipefail -c 'curl -fsSL https://zed.dev/install.sh | sh'; "
            "fi"
        )
    ],
)
