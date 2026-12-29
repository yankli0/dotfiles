from typing import NotRequired, TypedDict

from pydantic import with_config

from core.schema import STRICT


@with_config(STRICT)
class Backup(TypedDict):
    repo: str
    paths: list[str]
    vault: str
    item: str
    rclone_item: NotRequired[str]
    schedule: NotRequired[str]
    keep_daily: NotRequired[int]
    keep_weekly: NotRequired[int]
    keep_monthly: NotRequired[int]


class Settings(TypedDict):
    restic_backup: NotRequired[Backup]
