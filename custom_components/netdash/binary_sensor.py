"""Binary sensor platform for the netdash integration."""

from __future__ import annotations

from homeassistant.components.binary_sensor import BinarySensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import BINARY_SENSORS, CONF_HOST, DOMAIN, MANUFACTURER, MODEL
from .coordinator import NetdashCoordinator


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up netdash binary sensors."""
    coordinator: NetdashCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        NetdashBinarySensor(coordinator, description)
        for description in BINARY_SENSORS
    )


class NetdashBinarySensor(CoordinatorEntity[NetdashCoordinator], BinarySensorEntity):
    """Boolean status exposed by netdash."""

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
    def is_on(self) -> bool | None:
        """Return boolean state."""
        if not self.coordinator.data:
            return None
        value = self.coordinator.data.get(self.entity_description.key)
        if value is None:
            return None
        try:
            return bool(int(value))
        except (TypeError, ValueError):
            return None