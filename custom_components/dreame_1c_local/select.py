"""Suction level select for Dreame 1C local."""
from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import DreameConfigEntry
from .const import SUCTION_LEVELS, SUCTION_SIID_PIID
from .entity import DreameEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: DreameConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    async_add_entities([DreameSuction(entry.runtime_data, entry)])


class DreameSuction(DreameEntity, SelectEntity):
    _attr_translation_key = "suction_level"
    _attr_options = SUCTION_LEVELS

    def __init__(self, coordinator, entry) -> None:
        super().__init__(coordinator, entry, "suction_level")

    @property
    def current_option(self) -> str | None:
        level = (self.coordinator.data or {}).get("suction")
        if isinstance(level, int) and 0 <= level < len(SUCTION_LEVELS):
            return SUCTION_LEVELS[level]
        return None

    async def async_select_option(self, option: str) -> None:
        await self.coordinator.async_set(SUCTION_SIID_PIID, SUCTION_LEVELS.index(option), "suction")
