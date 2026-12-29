from importlib import import_module

from pydantic import ConfigDict, TypeAdapter

# reject unknown keys and don't convert types ("22" is not 22)
STRICT = ConfigDict(extra="forbid", strict=True)


def module_data(modules: list[str], get) -> dict:
    """Validate each picked module's settings and return them for chezmoi."""
    data = {}
    missing = object()
    for name in modules:
        settings = import_module(f"modules.{name}.schema").Settings
        values = {
            key: value
            for key in settings.__annotations__
            if (value := get(key, missing)) is not missing
        }
        data |= TypeAdapter(settings).validate_python(values, strict=True)
    return data
