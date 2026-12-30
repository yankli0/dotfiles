"""Control-host secret resolution (`bws://<key-or-uuid>`) via Bitwarden Secrets Manager SDK.

Used during deploys to fetch secrets for any target machine (servers or workstations).
Unrelated to the workstation SSH agent in `tasks/ssh.py`.
"""

import os
from functools import cache
from uuid import UUID

from bitwarden_sdk import BitwardenClient

_client: BitwardenClient | None = None
_ids_by_key: dict[str, str] | None = None


def _get_client() -> BitwardenClient:
    global _client
    if _client is not None:
        return _client

    token = os.environ.get("BWS_ACCESS_TOKEN")
    if not token:
        raise RuntimeError("Bitwarden auth not configured: set BWS_ACCESS_TOKEN")

    client = BitwardenClient()
    res = client.auth().login_access_token(token)
    if not res.success:
        raise RuntimeError(f"Bitwarden login failed: {res.error_message or 'unknown error'}")

    _client = client
    return client


def _resolve_id(client: BitwardenClient, ref: str) -> str:
    try:
        UUID(ref)
        return ref
    except ValueError:
        pass

    global _ids_by_key
    if _ids_by_key is None:
        org_id = os.environ.get("BWS_ORGANIZATION_ID")
        if not org_id:
            raise RuntimeError(
                f"Cannot look up Bitwarden secret {ref!r} by key: set BWS_ORGANIZATION_ID "
                "or reference the secret by UUID"
            )
        listing = client.secrets().list(org_id)
        if not listing.success or not listing.data:
            raise RuntimeError(f"Bitwarden list failed: {listing.error_message or 'unknown error'}")
        _ids_by_key = {item.key: str(item.id) for item in listing.data.data}

    if ref not in _ids_by_key:
        raise RuntimeError(f"Bitwarden secret key {ref!r} not found")
    return _ids_by_key[ref]


@cache
def secret(ref: str) -> str:
    """Resolve a `bws://<key-or-uuid>` secret reference (cached for the run)."""
    scheme, _, path = ref.partition("://")
    if scheme != "bws" or not path:
        raise RuntimeError(f"unsupported secret reference {ref!r} (expected bws://<key-or-uuid>)")

    client = _get_client()
    res = client.secrets().get(_resolve_id(client, path))
    if not res.success or not res.data:
        raise RuntimeError(f"cannot read {ref}: {res.error_message or 'failed'}")
    return res.data.value
