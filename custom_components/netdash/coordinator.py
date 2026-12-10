"""Data update coordinator for the netdash integration."""

from __future__ import annotations

import asyncio
import logging
from datetime import timedelta

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import API_PATH, CONF_HOST, CONF_TOKEN, DEFAULT_SCAN_INTERVAL, DOMAIN

_LOGGER = logging.getLogger(__name__)


class NetdashCoordinator(DataUpdateCoordinator[dict]):
    """Fetch data from netdash /api/ha."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        self.entry = entry
        self.host: str = entry.data[CONF_HOST].rstrip("/")
        self.token: str = entry.data[CONF_TOKEN]
        interval = int(
            entry.options.get("scan_interval", DEFAULT_SCAN_INTERVAL)
        )
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=timedelta(seconds=interval),
        )

    async def _async_update_data(self) -> dict:
        url = f"{self.host}{API_PATH}"
        session = async_get_clientsession(self.hass)
        try:
            async with asyncio.timeout(15):
                resp = await session.get(url, params={"token": self.token})
                if resp.status == 401:
                    raise UpdateFailed("Invalid API token")
                if resp.status != 200:
                    raise UpdateFailed(f"Unexpected HTTP status {resp.status}")
                data = await resp.json()
        except UpdateFailed:
            raise
        except (TimeoutError, asyncio.TimeoutError) as err:
            raise UpdateFailed(f"Timeout talking to netdash: {err}") from err
        except Exception as err:  # noqa: BLE001
            raise UpdateFailed(f"Cannot fetch netdash data: {err}") from err

        if not isinstance(data, dict):
            raise UpdateFailed("Invalid payload (expected JSON object)")
        return data