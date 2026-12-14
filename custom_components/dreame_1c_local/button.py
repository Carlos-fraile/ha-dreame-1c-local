"""Buttons for Dreame 1C local."""
from __future__ import annotations

from dataclasses import dataclass

from homeassistant.components.button import ButtonEntity, ButtonEntityDescription
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import DreameConfigEntry
from .const import (
    ACTION_LOCATE,
    ACTION_RESET_FILTER,
    ACTION_RESET_MAIN_BRUSH,
    ACTION_RESET_SIDE_BRUSH,
)
from .entity import DreameEntity


@dataclass(frozen=True, kw_only=True)
class DreameButtonDescription(ButtonEntityDescription):
    action: tuple[int, int]


BUTTONS: tuple[DreameButtonDescription, ...] = (
    DreameButtonDescription(key="locate", translation_key="locate", action=ACTION_LOCATE),
    DreameButtonDescription(
        key="reset_filter",
        translation_key="reset_filter",
        action=ACTION_RESET_FILTER,
        entity_category=EntityCategory.CONFIG,
    ),
    DreameButtonDescription(
        key="reset_main_brush",
        translation_key="reset_main_brush",
        action=ACTION_RESET_MAIN_BRUSH,
        entity_category=EntityCategory.CONFIG,
    ),
    DreameButtonDescription(
        key="reset_side_brush",
        translation_key="reset_side_brush",
        action=ACTION_RESET_SIDE_BRUSH,
        entity_category=EntityCategory.CONFIG,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant, entry: DreameConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator = entry.runtime_data
    async_add_entities(DreameButton(coordinator, entry, desc) for desc in BUTTONS)


class DreameButton(DreameEntity, ButtonEntity):
    entity_description: DreameButtonDescription

    def __init__(self, coordinator, entry, description: DreameButtonDescription) -> None:
        super().__init__(coordinator, entry, description.key)
        self.entity_description = description

    async def async_press(self) -> None:
        await self.coordinator.async_action(self.entity_description.action)
