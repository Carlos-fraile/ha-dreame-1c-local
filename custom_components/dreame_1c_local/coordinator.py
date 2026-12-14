"""Data update coordinator for Dreame 1C local."""
from __future__ import annotations

import logging
import time
from datetime import timedelta
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import DreameApi
from .const import DOMAIN, PROPS_FAST, PROPS_SLOW, SLOW_INTERVAL

_LOGGER = logging.getLogger(__name__)


class DreameCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Polls the robot; tolerates a few missed polls before marking it unavailable."""

    MAX_FAILURES = 3

    def __init__(
        self, hass: HomeAssistant, api: DreameApi, info: dict[str, Any], interval: int
    ) -> None:
        super().__init__(
            hass, _LOGGER, name=DOMAIN, update_interval=timedelta(seconds=interval)
        )
        self.api = api
        self.info = info
        self._failures = 0
        self._last_slow = 0.0

    async def _async_update_data(self) -> dict[str, Any]:
        slow = not self.data or (time.monotonic() - self._last_slow) > SLOW_INTERVAL
        props = PROPS_FAST + (PROPS_SLOW if slow else [])
        try:
            new = await self.hass.async_add_executor_job(self.api.get_props, props)
        except Exception as err:  # noqa: BLE001 - python-miio raises many types
            self._failures += 1
            if self._failures < self.MAX_FAILURES and self.data:
                _LOGGER.debug(
                    "Robot not responding (%s/%s), keeping last data: %s",
                    self._failures,
                    self.MAX_FAILURES,
                    err,
                )
                return self.data
            raise UpdateFailed(
                f"Robot not responding after {self._failures} attempts: {err}"
            ) from err
        if slow:
            self._last_slow = time.monotonic()
        self._failures = 0
        return {**(self.data or {}), **new}

    async def async_action(self, action: tuple[int, int]) -> None:
        await self.hass.async_add_executor_job(self.api.action, *action)
        await self.async_request_refresh()

    async def async_set(
        self, siid_piid: tuple[int, int], value: Any, key: str | None = None
    ) -> None:
        await self.hass.async_add_executor_job(self.api.set_prop, *siid_piid, value)
        if key and self.data is not None:
            # show the change right away; the next poll confirms it
            self.async_set_updated_data({**self.data, key: value})
        await self.async_request_refresh()
