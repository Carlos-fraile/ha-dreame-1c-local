"""Vacuum entity for Dreame 1C local."""
from __future__ import annotations

from typing import Any

from homeassistant.components.vacuum import (
    StateVacuumEntity,
    VacuumActivity,
    VacuumEntityFeature,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import DreameConfigEntry
from .const import (
    ACTION_LOCATE,
    ACTION_RETURN_HOME,
    ACTION_START,
    ACTION_STOP,
    SUCTION_LEVELS,
    SUCTION_SIID_PIID,
)
from .entity import DreameEntity

# Fan speed names shown by the vacuum card (vacuum fan speeds are not translatable).
FAN_SPEEDS = ["Silent", "Standard", "Medium", "Turbo"]

ACTIVITY = {
    1: VacuumActivity.CLEANING,
    2: VacuumActivity.IDLE,
    3: VacuumActivity.PAUSED,
    4: VacuumActivity.PAUSED,
    5: VacuumActivity.RETURNING,
    6: VacuumActivity.DOCKED,
}


async def async_setup_entry(
    hass: HomeAssistant, entry: DreameConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    async_add_entities([DreameVacuum(entry.runtime_data, entry)])


class DreameVacuum(DreameEntity, StateVacuumEntity):
    _attr_name = None
    _attr_fan_speed_list = FAN_SPEEDS
    _attr_supported_features = (
        VacuumEntityFeature.START
        | VacuumEntityFeature.STOP
        | VacuumEntityFeature.PAUSE
        | VacuumEntityFeature.RETURN_HOME
        | VacuumEntityFeature.LOCATE
        | VacuumEntityFeature.FAN_SPEED
        | VacuumEntityFeature.STATE
    )

    def __init__(self, coordinator, entry) -> None:
        super().__init__(coordinator, entry, "vacuum")

    @property
    def activity(self) -> VacuumActivity | None:
        data = self.coordinator.data or {}
        if data.get("fault"):
            return VacuumActivity.ERROR
        act = ACTIVITY.get(data.get("status"))
        # on the dock and charging while the status still says "idle"
        if act in (VacuumActivity.IDLE, None) and data.get("charging") in (1, 4):
            return VacuumActivity.DOCKED
        return act

    @property
    def fan_speed(self) -> str | None:
        level = (self.coordinator.data or {}).get("suction")
        if isinstance(level, int) and 0 <= level < len(FAN_SPEEDS):
            return FAN_SPEEDS[level]
        return None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        data = self.coordinator.data or {}
        return {"error_code": data.get("fault"), "raw_status": data.get("status")}

    async def async_start(self) -> None:
        await self.coordinator.async_action(ACTION_START)

    async def async_stop(self, **kwargs: Any) -> None:
        await self.coordinator.async_action(ACTION_STOP)

    async def async_pause(self) -> None:
        await self.coordinator.async_action(ACTION_STOP)

    async def async_return_to_base(self, **kwargs: Any) -> None:
        await self.coordinator.async_action(ACTION_RETURN_HOME)

    async def async_locate(self, **kwargs: Any) -> None:
        await self.coordinator.async_action(ACTION_LOCATE)

    async def async_set_fan_speed(self, fan_speed: str, **kwargs: Any) -> None:
        if fan_speed in FAN_SPEEDS:
            level = FAN_SPEEDS.index(fan_speed)
        elif fan_speed in SUCTION_LEVELS:
            level = SUCTION_LEVELS.index(fan_speed)
        else:
            return
        await self.coordinator.async_set(SUCTION_SIID_PIID, level, "suction")
