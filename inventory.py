personal_machines = [
    (
        "@local",
        {
            "machine_name": "brisingamen",
            "roles": ["shell", "system", "env", "ssh", "client"],
            "ssh_agent": {"source": "proton_pass", "vault": "dotfiles"},
        },
    ),
    (
        "gleipnir",
        {
            "machine_name": "gleipnir",
            "roles": ["shell", "system", "env", "ssh", "client"],
            "ssh_agent": {"source": "proton_pass", "vault": "dotfiles"},
        },
    ),
    ("geko", {"machine_name": "geko", "roles": ["shell", "system", "env", "ssh"]}),
]
