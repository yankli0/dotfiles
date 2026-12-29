from typing import NotRequired, TypedDict

from pydantic import with_config

from core.schema import STRICT


@with_config(STRICT)
class Serve(TypedDict):
    https_port: int
    target: int | str


class Settings(TypedDict):
    tailscale_serve: NotRequired[dict[str, Serve]]
