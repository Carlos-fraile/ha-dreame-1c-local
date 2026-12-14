"""Synchronous access to the robot over miIO/MIoT (always called from the executor)."""
from __future__ import annotations

from typing import Any

# The robot accepts at most ~15 properties per request.
_CHUNK = 12


class DreameApi:
    """Thin wrapper around python-miio's generic Device."""

    def __init__(self, host: str, token: str) -> None:
        from miio import Device  # deferred import: python-miio is heavy

        self._dev = Device(host, token, timeout=5)
        self._dev.retry_count = 2

    def info(self) -> dict[str, Any]:
        """Return miIO.info (model, mac, firmware...)."""
        info = self._dev.info()
        return {
            "model": info.model,
            "mac": info.mac_address,
            "firmware": info.firmware_version,
            "hardware": info.hardware_version,
        }

    def get_props(self, props: list[tuple[str, int, int]]) -> dict[str, Any]:
        data: dict[str, Any] = {}
        for i in range(0, len(props), _CHUNK):
            chunk = props[i : i + _CHUNK]
            req = [{"did": key, "siid": siid, "piid": piid} for key, siid, piid in chunk]
            for res in self._dev.send("get_properties", req):
                if res.get("code") == 0:
                    data[res["did"]] = res.get("value")
        return data

    def action(self, siid: int, aiid: int) -> None:
        self._dev.send("action", {"did": "action", "siid": siid, "aiid": aiid, "in": []})

    def set_prop(self, siid: int, piid: int, value: Any) -> None:
        self._dev.send(
            "set_properties", [{"did": "set", "siid": siid, "piid": piid, "value": value}]
        )
