"""Resolve Bitwarden Secrets Manager references on the control host."""

import os
from collections.abc import Generator
from contextlib import contextmanager
from functools import cache
from uuid import UUID

from bitwarden_sdk import BitwardenClient


@cache
def get(ref: str) -> str:
    try:
        secret_id = str(UUID(ref))
    except ValueError:
        secret_id = _id_for_key(ref)

    client = _client()

    with _request("secret retrieval"):
        secret = client.secrets().get(secret_id)

    if not secret.success or secret.data is None:
        raise RuntimeError("Bitwarden secret retrieval failed")

    return secret.data.value


def _id_for_key(key: str) -> str:
    match _keys().get(key, []):
        case [secret_id]:
            return secret_id
        case []:
            raise RuntimeError("Bitwarden key not found")
        case _:
            raise RuntimeError("Ambiguous Bitwarden key, use its UUID")


@cache
def _keys() -> dict[str, list[str]]:
    org = os.environ.get("BWS_ORGANIZATION_ID")
    if not org:
        raise RuntimeError("Set BWS_ORGANIZATION_ID for lookup by key")

    client = _client()

    with _request("listing"):
        listing = client.secrets().list(org)

    if not listing.success or listing.data is None:
        raise RuntimeError("Bitwarden listing failed")

    keys: dict[str, list[str]] = {}
    for item in listing.data.data:
        keys.setdefault(item.key, []).append(str(item.id))
    return keys


@cache
def _client() -> BitwardenClient:
    token = os.environ.get("BWS_ACCESS_TOKEN")
    if not token:
        raise RuntimeError("Set BWS_ACCESS_TOKEN for secret lookup")

    client = BitwardenClient()

    with _request("login"):
        login = client.auth().login_access_token(token)

    if not login.success:
        raise RuntimeError("Bitwarden login failed")

    return client


@contextmanager
def _request(action: str) -> Generator[None]:
    # SDK errors may include sensitive details.
    try:
        yield
    except Exception:
        raise RuntimeError(f"Bitwarden {action} failed") from None
