"""Shared entity base."""

from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, RESORTS
from .coordinator import SkiStarCoordinator


class SkiStarEntity(CoordinatorEntity[SkiStarCoordinator]):
    _attr_has_entity_name = True

    def __init__(self, coordinator: SkiStarCoordinator, area: str) -> None:
        super().__init__(coordinator)
        self._area = area
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, f"{coordinator.config_entry.entry_id}_{area}")},
            name=coordinator.area_name(area)
            if coordinator.area_name(area).startswith(RESORTS[coordinator.resort]["name"])
            else f"{RESORTS[coordinator.resort]['name']} {coordinator.area_name(area)}",
            manufacturer="SkiStar",
        )

    @property
    def area_data(self) -> dict:
        return (self.coordinator.data or {}).get("areas", {}).get(self._area, {})
