"""One binary sensor per lift (on = open)."""

from __future__ import annotations

from homeassistant.components.binary_sensor import BinarySensorEntity
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import hours
from .coordinator import SkiStarConfigEntry, SkiStarCoordinator
from .entity import SkiStarEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: SkiStarConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator = entry.runtime_data
    known: set[str] = set()

    @callback
    def add_new() -> None:
        new = []
        for slug, area in (coordinator.data or {}).get("areas", {}).items():
            for item in area["items"]:
                if item["kind"] == "lift" and item["id"] not in known:
                    known.add(item["id"])
                    new.append(SkiStarLift(coordinator, slug, item["id"]))
        if new:
            async_add_entities(new)

    add_new()
    entry.async_on_unload(coordinator.async_add_listener(add_new))


class SkiStarLift(SkiStarEntity, BinarySensorEntity):
    _attr_icon = "mdi:gondola"

    def __init__(self, coordinator: SkiStarCoordinator, area: str, item_id: str) -> None:
        super().__init__(coordinator, area)
        self._item_id = item_id
        self._attr_unique_id = f"{coordinator.config_entry.entry_id}_{item_id}"

    @property
    def _item(self) -> dict | None:
        return next((i for i in self.area_data.get("items", []) if i["id"] == self._item_id), None)

    @property
    def available(self) -> bool:
        return super().available and self._item is not None

    @property
    def name(self) -> str | None:
        item = self._item
        return f"{item['number']} {item['name']}".strip() if item else None

    @property
    def _phase(self) -> str | None:
        item = self._item
        return self.coordinator.phase(self._area, item) if item else None

    @property
    def is_on(self) -> bool | None:
        """On while the lift is running now (open today and inside its hours)."""
        phase = self._phase
        return None if phase is None else phase in hours.PHASES_RUNNING

    @property
    def extra_state_attributes(self) -> dict:
        item = self._item or {}
        window = item.get("hours") or self.coordinator.area_hours(self._area)
        attrs = {
            "phase": self._phase,
            "open_today": item.get("open"),
            "opens": window[0] if window else None,
            "closes": window[1] if window else None,
        }
        attrs.update({k: item[k] for k in ("status", "queue") if item.get(k)})
        return attrs
