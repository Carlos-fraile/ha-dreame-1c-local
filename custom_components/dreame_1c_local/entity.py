"""Base entity for Dreame 1C local."""
from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.helpers.device_registry import CONNECTION_NETWORK_MAC, DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import DreameCoordinator


class DreameEntity(CoordinatorEntity[DreameCoordinator]):
    _attr_has_entity_name = True

    def __init__(self, coordinator: DreameCoordinator, entry: ConfigEntry, key: str) -> None:
        super().__init__(coordinator)
        uid = entry.unique_id or entry.entry_id
        self._attr_unique_id = f"{uid}_{key}"
        info = coordinator.info
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, uid)},
            connections={(CONNECTION_NETWORK_MAC, info["mac"])} if info.get("mac") else set(),
            name=entry.title,
            manufacturer="Dreame",
            model=info.get("model"),
            sw_version=info.get("firmware"),
            hw_version=info.get("hardware"),
        )

    @property
    def available(self) -> bool:
        return super().available and bool(self.coordinator.data)
