from pyinfra import host
from pyinfra.facts.server import Home
from pyinfra.operations import dnf, files

# Ghostty COPR and package
dnf.repo(
    name="Enable the Ghostty COPR repository",
    src="scottames-ghostty",
    baseurl="https://download.copr.fedorainfracloud.org/results/scottames/ghostty/fedora-$releasever-$basearch/",
    description="Copr repo for ghostty owned by scottames",
    gpgkey="https://download.copr.fedorainfracloud.org/results/scottames/ghostty/pubkey.gpg",
    _sudo=True,
)

dnf.packages(
    name="Install Ghostty",
    packages=["ghostty"],
    _sudo=True,
)

# Terminal preferences
files.template(
    name="Render Ghostty config",
    src="files/ghostty/config.j2",
    theme=host.data.desktop["ghostty"]["theme"],
    dest=f"{host.get_fact(Home)}/.config/ghostty/config",
    create_remote_dir=True,
)
