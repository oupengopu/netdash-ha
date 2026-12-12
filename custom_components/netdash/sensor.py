"""Sensor platform for the netdash integration."""

from __future__ import annotations

from homeassistant.components.sensor import SensorEntity, SensorStateClass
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
    entities: list[SensorEntity] = [NetdashDevicesSensor(coordinator)]
    entities.extend(NetdashSensor(coordinator, d) for d in SENSORS)
    async_add_entities(entities)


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

class NetdashDevicesSensor(CoordinatorEntity[NetdashCoordinator], SensorEntity):
    """设备列表：state = 在线设备数，attributes.devices = 全部设备明细。

    每台设备都带 online / status（在线/离线），离线设备也保留在列表里。
    """

    _attr_has_entity_name = True
    _attr_name = "Devices"
    _attr_icon = "mdi:devices"
    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(self, coordinator: NetdashCoordinator) -> None:
        super().__init__(coordinator)
        host = coordinator.entry.data[CONF_HOST]
        self._attr_unique_id = f"{host}_devices"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, host)},
            manufacturer=MANUFACTURER,
            model=MODEL,
            name="netdash",
            configuration_url=host,
        )

    @property
    def native_value(self) -> int:
        return len(self._online_devices())

    def _all_devices(self) -> list[dict]:
        return list((self.coordinator.data or {}).get("devices") or [])

    def _online_devices(self) -> list[dict]:
        return [d for d in self._all_devices() if d.get("online")]

    @property
    def extra_state_attributes(self) -> dict:
        online = self._online_devices()
        total = self._all_devices()
        return {
            "devices": [
                {
                    "name": d.get("name") or d.get("ip") or d.get("mac"),
                    "ip": d.get("ip"),
                    "mac": d.get("mac"),
                    "vendor": d.get("vendor"),
                    "link": d.get("link"),
                    "type": d.get("type"),
                    "online": bool(d.get("online")),
                    "status": "在线" if d.get("online") else "离线",
                    "online_src": d.get("online_src"),
                    "last_offline": d.get("last_offline"),
                }
                for d in total
            ],
            "online_count": len(online),
            "offline_count": len(total) - len(online),
            "total_count": len(total),
        }