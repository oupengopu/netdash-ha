"""Real-time Kea lease event bridge for the netdash integration."""

from __future__ import annotations

import asyncio
import logging

from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .const import LEASE_EVENT_TYPE, LEASE_EVENTS_PATH
from .coordinator import NetdashCoordinator

_LOGGER = logging.getLogger(__name__)


async def async_lease_event_loop(
    hass: HomeAssistant, coordinator: NetdashCoordinator
) -> None:
    """Long-poll netdash for Kea lease events and fire them on the HA bus.

    This is a held HTTP request, not a periodic data poll: netdash responds as
    soon as a Kea lease event arrives (or after the timeout, then reconnects).
    """
    session = async_get_clientsession(hass)
    url = f"{coordinator.host}{LEASE_EVENTS_PATH}"
    since = -1

    while True:
        try:
            async with asyncio.timeout(40):
                resp = await session.get(
                    url,
                    params={
                        "token": coordinator.token,
                        "since": since,
                        "timeout": 25,
                    },
                )
                if resp.status == 401:
                    _LOGGER.error("netdash lease event stream: invalid API token")
                    await asyncio.sleep(60)
                    continue
                if resp.status != 200:
                    raise RuntimeError(f"HTTP {resp.status}")
                data = await resp.json()

            if not isinstance(data, dict):
                raise RuntimeError("invalid lease event payload")

            seq = int(data.get("seq", since))
            if since >= 0 and seq < since:
                # netdash restarted: its event sequence restarted from 0.
                since = 0
                continue
            for event in data.get("events") or []:
                if isinstance(event, dict):
                    hass.bus.async_fire(LEASE_EVENT_TYPE, event)

            since = seq
        except asyncio.CancelledError:
            raise
        except Exception as err:  # noqa: BLE001
            _LOGGER.debug("netdash lease event stream error: %s", err)
            await asyncio.sleep(5)
