workstations = [
    (
        "@local",
        {
            "machine_name": "brisingamen",
            "modules": ["base", "ssh", "tailscale", "syncthing", "desktop"],
            "desktop": {
                "cosmic": {"theme": "brisingamen"},
                "ghostty": {"theme": "Catppuccin Mocha"},
            },
        },
    ),
    (
        "gleipnir",
        {
            "machine_name": "gleipnir",
            "modules": ["base", "ssh", "tailscale", "syncthing", "desktop"],
            "desktop": {
                "cosmic": {"theme": "gleipnir"},
                "ghostty": {"theme": "Gruvbox Dark"},
            },
        },
    ),
]

servers = [
    (
        "geko",
        {
            "machine_name": "geko",
            "modules": ["base", "tailscale", "syncthing", "server"],
        },
    ),
]
