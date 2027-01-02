"""Check configuration syntax without rendering templates or loading secrets."""

import tomllib
from pathlib import Path

from jinja2 import Environment

files = Path("files")
jinja = Environment()

for path in files.rglob("*.toml"):
    tomllib.loads(path.read_text())

for path in files.rglob("*.j2"):
    jinja.parse(path.read_text(), filename=str(path))
