"""Dreame 1C local: local control of the Dreame / Xiaomi Mi Robot Vacuum-Mop 1C (dreame.vacuum.mc1808)."""
from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST, CONF_TOKEN, Platform
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryNotReady

from .api import DreameApi
from .const import CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL
from .coordinator import DreameCoordinator

PLATFORMS = [Platform.VACUUM, Platform.SENSOR, Platform.SELECT, Platform.BUTTON]

type DreameConfigEntry = ConfigEntry[DreameCoordinator]


async def async_setup_entry(hass: HomeAssistant, entry: DreameConfigEntry) -> bool:
    api = await hass.async_add_executor_job(
        DreameApi, entry.data[CONF_HOST], entry.data[CONF_TOKEN]
    )
    try:
        info = await hass.async_add_executor_job(api.info)
    except Exception as err:  # noqa: BLE001
        raise ConfigEntryNotReady(f"Cannot reach the robot: {err}") from err

    interval = entry.options.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL)
    coordinator = DreameCoordinator(hass, api, info, interval)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(_async_reload))
    return True


async def _async_reload(hass: HomeAssistant, entry: DreameConfigEntry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: DreameConfigEntry) -> bool:
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
