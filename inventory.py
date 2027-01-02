import socket
from os import environ

from group_data.workstations import desktop as _desktop

_workstations = {
    "brisingamen": {
        "desktop": {
            "cosmic": {"theme": "brisingamen"},
            "ghostty": {"theme": "Catppuccin Mocha"},
        },
    },
    "gleipnir": {
        "desktop": {
            "cosmic": {"theme": "gleipnir"},
            "ghostty": {"theme": "Gruvbox Dark"},
        },
    },
}
_servers = {"geko": {}}

# Use the local connector for the selected machine or the current hostname.
_selected = environ.get("DOTFILES_LOCAL_MACHINE")
_local = _selected or socket.gethostname().split(".")[0]


def _merge(defaults: dict, overrides: dict) -> dict:
    """Pyinfra replaces top-level values. Preserve nested workstation defaults."""
    merged = defaults.copy()
    for key, value in overrides.items():
        if isinstance(value, dict) and isinstance(defaults.get(key), dict):
            value = _merge(defaults[key], value)
        merged[key] = value
    return merged


def _targets(machines: dict[str, dict], **defaults: dict) -> list[tuple[str, dict]]:
    targets = []
    for name, data in machines.items():
        if _selected is not None and name != _selected:
            continue
        target = "@local" if name == _local else name
        targets.append((target, {"machine_name": name, **_merge(defaults, data)}))
    return targets


workstations = _targets(_workstations, desktop=_desktop)
servers = _targets(_servers)

if _selected is not None and len(workstations + servers) != 1:
    raise ValueError(f"Expected one inventory machine named {_selected!r}")
