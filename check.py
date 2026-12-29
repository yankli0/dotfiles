"""Validate every host and apply its dotfiles into an empty temporary home."""
import json
import runpy
import subprocess
import tempfile

from inventory import servers, workstations
from core.collect import ROOT, collect_dotfiles
from core.schema import module_data

for group, hosts in (("workstations", workstations), ("servers", servers)):
    defaults = runpy.run_path(str(ROOT / "group_data/all.py"))
    defaults |= runpy.run_path(str(ROOT / f"group_data/{group}.py"))
    for _, host in hosts:
        values = defaults | host
        data = module_data(values["modules"], values.get)
        source = collect_dotfiles(values["machine_name"], values["modules"])
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run(
                ["chezmoi", "--source", str(source), "--destination", tmp,
                 "--persistent-state", f"{tmp}.state",
                 "--override-data", json.dumps(data), "apply"],
                check=True,
            )
        print(values["machine_name"], "ok")
