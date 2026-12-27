from pyinfra.operations import dnf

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
