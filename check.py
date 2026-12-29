"""Validate every host and apply its dotfiles into an empty temporary home."""
import json
import runpy
import subprocess
import tempfile

from core.collect import ROOT, collect_dotfiles
from core.schema import module_data
from inventory import servers, workstations


def load_group(name: str) -> dict:
    return runpy.run_path(str(ROOT / f"group_data/{name}.py"))


def check_host(values: dict) -> None:
    name = values["machine_name"]
    modules = values["modules"]

    data = module_data(modules, values.get)
    source = collect_dotfiles(name, modules)

    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(
            [
                "chezmoi",
                "--source", str(source),
                "--destination", tmp,
                "--persistent-state", f"{tmp}.state",
                "--override-data", json.dumps(data),
                "apply",
            ],
            check=True,
        )
    print(name, "ok")


common = load_group("all")
for group, hosts in (("workstations", workstations), ("servers", servers)):
    group_defaults = common | load_group(group)
    for _, host in hosts:
        check_host(group_defaults | host)
