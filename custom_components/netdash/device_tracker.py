"""Device tracker platform for the netdash integration.

每个 netdash 设备列表中的客户端都会生成一个 device_tracker：
  home     = 在线
  not_home = 离线
"""

from __future__ import annotations

import re
import unicodedata

from homeassistant.components.device_tracker import SourceType, TrackerEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import CONF_HOST, DOMAIN, MANUFACTURER
from .coordinator import NetdashCoordinator


def _slug(text: str) -> str:
    """ASCII slug; 中文等非 ASCII 名称会得到空串（回退用 MAC 后缀）。"""
    text = unicodedata.normalize("NFKD", text or "")
    text = text.encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up netdash device trackers (dynamic, follows the device list)."""
    coordinator: NetdashCoordinator = hass.data[DOMAIN][entry.entry_id]
    known: set[str] = set()
    used_ids: set[str] = set()

    @callback
    def _add_devices() -> None:
        data = coordinator.data or {}
        new_entities: list[NetdashTracker] = []
        for dev in data.get("devices") or []:
            mac = (dev.get("mac") or "").strip().lower()
            if not mac or mac in known:
                continue
            known.add(mac)
            new_entities.append(NetdashTracker(coordinator, dev, used_ids))
        if new_entities:
            async_add_entities(new_entities)

    _add_devices()
    entry.async_on_unload(coordinator.async_add_listener(_add_devices))


class NetdashTracker(CoordinatorEntity[NetdashCoordinator], TrackerEntity):
    """One LAN client from the netdash device list."""

    _attr_has_entity_name = False
    _attr_source_type = SourceType.ROUTER

    def __init__(
        self,
        coordinator: NetdashCoordinator,
        dev: dict,
        used_ids: set[str],
    ) -> None:
        super().__init__(coordinator)
        self._mac = (dev.get("mac") or "").strip().lower()
        host = coordinator.entry.data[CONF_HOST]
        self._attr_unique_id = f"{host}_{self._mac}"

        display = dev.get("name") or dev.get("ip") or self._mac
        self._attr_name = display

        slug = _slug(str(display))
        if not slug:
            # 中文/特殊名称：用 MAC 尾 6 位保证可预测
            slug = "mac_" + self._mac.replace(":", "")[-6:]
        entity_id = f"device_tracker.netdash_{slug}"
        base = entity_id
        n = 2
        while entity_id in used_ids:
            entity_id = f"{base}_{n}"
            n += 1
        used_ids.add(entity_id)
        self.entity_id = entity_id

        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, self._mac)},
            name=display,
            manufacturer=dev.get("vendor") or MANUFACTURER,
            model="Network client",
            via_device=(DOMAIN, host),
        )

    def _dev(self) -> dict | None:
        for dev in (self.coordinator.data or {}).get("devices") or []:
            if (dev.get("mac") or "").strip().lower() == self._mac:
                return dev
        return None

    @property
    def available(self) -> bool:
        return super().available and self._dev() is not None

    @property
    def is_connected(self) -> bool:
        dev = self._dev()
        return bool(dev and dev.get("online"))

    @property
    def mac_address(self) -> str:
        return self._mac

    @property
    def ip_address(self) -> str | None:
        dev = self._dev() or {}
        return dev.get("ip") or None

    @property
    def extra_state_attributes(self) -> dict:
        dev = self._dev() or {}
        return {
            "ip": dev.get("ip"),
            "mac": self._mac,
            "vendor": dev.get("vendor"),
            "link": dev.get("link"),
            "type": dev.get("type"),
            "online_src": dev.get("online_src"),
            "last_offline": dev.get("last_offline"),
        }