"""Sensor platform for the netdash integration."""

from __future__ import annotations

from homeassistant.components.sensor import SensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import CONF_HOST, DOMAIN, MANUFACTURER, MODEL, SENSORS
from .coordinator import NetdashCoordinator


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up netdash sensors."""
    coordinator: NetdashCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        NetdashSensor(coordinator, description) for description in SENSORS
    )


class NetdashSensor(CoordinatorEntity[NetdashCoordinator], SensorEntity):
    """Representation of one netdash metric."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: NetdashCoordinator, description) -> None:
        super().__init__(coordinator)
        self.entity_description = description
        host = coordinator.entry.data[CONF_HOST]
        self._attr_unique_id = f"{host}_{description.key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, host)},
            manufacturer=MANUFACTURER,
            model=MODEL,
            name="netdash",
            configuration_url=host,
        )

    @property
    def native_value(self):
        """Return the value from coordinator data."""
        if not self.coordinator.data:
            return None
        value = self.coordinator.data.get(self.entity_description.key)
        if isinstance(value, (int, float)):
            return value
        if value in (None, ""):
            return None
        return str(value)