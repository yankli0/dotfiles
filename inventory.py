workstations = [
    (
        "@local",
        {
            "machine_name": "brisingamen",
            "modules": ["system", "shell", "ssh", "network", "desktop"],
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
            "modules": ["system", "shell", "ssh", "network", "desktop"],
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
            "modules": ["system", "shell", "network", "server"],
        },
    ),
]
