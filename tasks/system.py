from pathlib import Path

from pyinfra import host
from pyinfra.operations import files, server

from operations.chezmoi import apply as chezmoi_apply
from operations.chezmoi import install as chezmoi_install

files.directory(
    name="Create the shared config directory",
    path=host.data.system_config_dir,
)

machine_name = host.data.get("machine_name")
server.hostname(
    name=f"Set machine hostname to {machine_name}",
    hostname=machine_name,
    _sudo=True,
)

chezmoi_install(name="Install chezmoi")

if host.name == "@local":
    chezmoi_apply(
        name="Apply repository chezmoi files",
        source_path=str(Path(__file__).resolve().parents[1] / "chezmoi"),
    )
