"""Resolve Bitwarden Secrets Manager references on the control host."""

import os
from functools import cache
from uuid import UUID

from bitwarden_sdk import BitwardenClient


@cache
def _client() -> BitwardenClient:
    token = os.environ.get("BWS_ACCESS_TOKEN")
    if not token:
        raise RuntimeError("Set BWS_ACCESS_TOKEN for secret lookup")
    client = BitwardenClient()
    try:
        login = client.auth().login_access_token(token)
    except Exception:
        raise RuntimeError("Bitwarden login failed") from None
    if not login.success:
        raise RuntimeError("Bitwarden login failed")
    return client


@cache
def _keys() -> dict[str, list[str]]:
    org = os.environ.get("BWS_ORGANIZATION_ID")
    if not org:
        raise RuntimeError("Set BWS_ORGANIZATION_ID for lookup by key")
    client = _client()
    try:
        result = client.secrets().list(org)
    except Exception:
        raise RuntimeError("Bitwarden listing failed") from None
    if not result.success or result.data is None:
        raise RuntimeError("Bitwarden listing failed")
    keys: dict[str, list[str]] = {}
    for item in result.data.data:
        keys.setdefault(item.key, []).append(str(item.id))
    return keys


def _resolve(ref: str) -> str:
    try:
        return str(UUID(ref))
    except ValueError:
        matches = _keys().get(ref, [])
    if not matches:
        raise RuntimeError("Bitwarden key not found")
    if len(matches) > 1:
        raise RuntimeError("Ambiguous Bitwarden key, use its UUID")
    return matches[0]


@cache
def get(ref: str) -> str:
    secret_id = _resolve(ref)
    client = _client()
    try:
        result = client.secrets().get(secret_id)
    except Exception:
        raise RuntimeError("Bitwarden secret retrieval failed") from None
    if not result.success or result.data is None:
        raise RuntimeError("Bitwarden secret retrieval failed")
    return result.data.value
