from typing import NotRequired, TypedDict

from pydantic import with_config

from core.schema import STRICT


@with_config(STRICT)
class Ghostty(TypedDict):
    theme: str


@with_config(STRICT)
class Cosmic(TypedDict):
    theme: str


@with_config(STRICT)
class Desktop(TypedDict):
    ghostty: Ghostty
    cosmic: NotRequired[Cosmic]


class Settings(TypedDict):
    desktop: Desktop
    flatpak_apps: list[str | dict[str, str]]
