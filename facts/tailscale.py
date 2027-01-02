"""Inspect Tailscale login and Serve configuration."""

import json

from pyinfra.api import FactBase, FactError


class TailscaleStatus(FactBase[dict]):
    def command(self) -> str:
        return "tailscale status --json"

    def process(self, output: list[str]) -> dict:
        return json.loads("\n".join(output))


class TailscaleServe(FactBase[dict]):
    def command(self) -> str:
        return "tailscale serve status --json"

    def process(self, output: list[str]) -> dict:
        routes = json.loads("\n".join(output))
        if routes is None:  # Tailscale reports null before the first route.
            return {}
        if not isinstance(routes, dict):
            raise FactError("Unexpected Tailscale Serve configuration")
        return routes
