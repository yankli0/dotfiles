import socket

# Whichever host runs pyinfra targets itself as @local; other hosts connect over SSH (Tailscale).
_LOCAL_HOST = socket.gethostname().split(".")[0]


def _target(name: str) -> str:
    return "@local" if name == _LOCAL_HOST else name


workstations = [
    (
        _target("brisingamen"),
        {
            "machine_name": "brisingamen",
            "desktop": {
                "cosmic": {"theme": "brisingamen"},
                "ghostty": {"theme": "Catppuccin Mocha"},
            },
        },
    ),
    (
        _target("gleipnir"),
        {
            "machine_name": "gleipnir",
            "desktop": {
                "cosmic": {"theme": "gleipnir"},
                "ghostty": {"theme": "Gruvbox Dark"},
            },
        },
    ),
]

servers = [
    (
        _target("geko"),
        {
            "machine_name": "geko",
        },
    ),
]
