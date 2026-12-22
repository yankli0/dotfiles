personal_machines = [
    (
        "@local",
        {
            "machine_name": "brisingamen",
            "roles": ["shell", "system", "env", "ssh", "sync", "client"],
            "ssh_agent": {"source": "proton_pass", "vault": "Dotfiles"},
        },
    ),
    (
        "gleipnir",
        {
            "machine_name": "gleipnir",
            "roles": ["shell", "system", "env", "ssh", "sync", "client"],
            "ssh_agent": {"source": "proton_pass", "vault": "Dotfiles"},
        },
    ),
    (
        "geko",
        {
            "machine_name": "geko",
            "roles": ["shell", "system", "env", "ssh", "sync"],
            "linger": True,
        },
    ),
]
