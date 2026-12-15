"""Per-area sensors."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import UnitOfLength, UnitOfSpeed, UnitOfTemperature
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import hours
from .coordinator import SkiStarConfigEntry, SkiStarCoordinator
from .entity import SkiStarEntity


@dataclass(frozen=True, kw_only=True)
class SkiStarSensorDescription(SensorEntityDescription):
    value_fn: Callable[[dict], Any] | None = None
    coord_fn: Callable[[SkiStarCoordinator, str, dict], Any] | None = None


def _count(kind: str) -> Callable[[dict], int]:
    return lambda area: sum(1 for i in area.get("items", []) if i["kind"] == kind and i["open"])


def _weather(*path: str) -> Callable[[dict], Any]:
    def getter(area: dict) -> Any:
        node: Any = area.get("weather", {})
        for key in path:
            node = node.get(key) if isinstance(node, dict) else None
        return node

    return getter


def _running(kind: str) -> Callable[[SkiStarCoordinator, str, dict], int]:
    return lambda c, slug, area: sum(
        1 for i in area.get("items", []) if i["kind"] == kind and c.phase(slug, i) in hours.PHASES_RUNNING
    )


def _hours_text(c: SkiStarCoordinator, slug: str, area: dict) -> str | None:
    value = c.area_hours(slug)
    return f"{value[0]}–{value[1]}" if value else None


SENSORS: tuple[SkiStarSensorDescription, ...] = (
    SkiStarSensorDescription(
        key="lifts_running", translation_key="lifts_running", icon="mdi:gondola",
        state_class=SensorStateClass.MEASUREMENT, coord_fn=_running("lift"),
    ),
    SkiStarSensorDescription(
        key="slopes_running", translation_key="slopes_running", icon="mdi:ski",
        state_class=SensorStateClass.MEASUREMENT, coord_fn=_running("slope"),
    ),
    SkiStarSensorDescription(
        key="opening_hours", translation_key="opening_hours", icon="mdi:clock-outline", coord_fn=_hours_text,
    ),
    SkiStarSensorDescription(
        key="lifts_open", translation_key="lifts_open", icon="mdi:gondola",
        state_class=SensorStateClass.MEASUREMENT, value_fn=_count("lift"),
    ),
    SkiStarSensorDescription(
        key="slopes_open", translation_key="slopes_open", icon="mdi:ski",
        state_class=SensorStateClass.MEASUREMENT, value_fn=_count("slope"),
    ),
    SkiStarSensorDescription(
        key="snow_terrain", translation_key="snow_terrain", icon="mdi:snowflake",
        native_unit_of_measurement=UnitOfLength.CENTIMETERS, device_class=SensorDeviceClass.DISTANCE,
        state_class=SensorStateClass.MEASUREMENT, value_fn=_weather("snow", "terrain"),
    ),
    SkiStarSensorDescription(
        key="snow_slope", translation_key="snow_slope", icon="mdi:snowflake",
        native_unit_of_measurement=UnitOfLength.CENTIMETERS, device_class=SensorDeviceClass.DISTANCE,
        state_class=SensorStateClass.MEASUREMENT, value_fn=_weather("snow", "slope"),
    ),
    SkiStarSensorDescription(
        key="snowfall_24h", translation_key="snowfall_24h", icon="mdi:weather-snowy",
        native_unit_of_measurement=UnitOfLength.CENTIMETERS, device_class=SensorDeviceClass.DISTANCE,
        state_class=SensorStateClass.MEASUREMENT, value_fn=_weather("snow", "24 hour snowfall"),
    ),
    SkiStarSensorDescription(
        key="temperature_top", translation_key="temperature_top",
        native_unit_of_measurement=UnitOfTemperature.CELSIUS, device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT, value_fn=_weather("top", "temperature"),
    ),
    SkiStarSensorDescription(
        key="temperature_valley", translation_key="temperature_valley",
        native_unit_of_measurement=UnitOfTemperature.CELSIUS, device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT, value_fn=_weather("valley", "temperature"),
    ),
    SkiStarSensorDescription(
        key="wind_top", translation_key="wind_top",
        native_unit_of_measurement=UnitOfSpeed.METERS_PER_SECOND, device_class=SensorDeviceClass.WIND_SPEED,
        state_class=SensorStateClass.MEASUREMENT, value_fn=_weather("top", "wind"),
    ),
    SkiStarSensorDescription(
        key="condition", translation_key="condition", icon="mdi:weather-partly-cloudy",
        value_fn=_weather("condition"),
    ),
)


async def async_setup_entry(
    hass: HomeAssistant, entry: SkiStarConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator = entry.runtime_data
    async_add_entities(
        SkiStarSensor(coordinator, slug, description)
        for slug in coordinator.area_slugs
        for description in SENSORS
    )


class SkiStarSensor(SkiStarEntity, SensorEntity):
    entity_description: SkiStarSensorDescription

    def __init__(self, coordinator: SkiStarCoordinator, area: str, description) -> None:
        super().__init__(coordinator, area)
        self.entity_description = description
        self._attr_unique_id = f"{coordinator.config_entry.entry_id}_{area}_{description.key}"

    @property
    def available(self) -> bool:
        return super().available and bool(self.area_data)

    @property
    def native_value(self) -> Any:
        description = self.entity_description
        if description.coord_fn:
            return description.coord_fn(self.coordinator, self._area, self.area_data)
        return description.value_fn(self.area_data)
