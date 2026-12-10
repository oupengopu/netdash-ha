"""Config flow for the netdash integration."""

from __future__ import annotations

import asyncio
import logging
from typing import Any

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.core import HomeAssistant, callback
from homeassistant.data_entry_flow import FlowResult
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .const import (
    API_PATH,
    CONF_HOST,
    CONF_TOKEN,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
    MAX_SCAN_INTERVAL,
    MIN_SCAN_INTERVAL,
)

_LOGGER = logging.getLogger(__name__)


async def _validate(hass: HomeAssistant, host: str, token: str) -> dict[str, Any]:
    """Try to fetch /api/ha; raises ValueError with a translation key on failure."""
    url = f"{host.rstrip('/')}{API_PATH}"
    session = async_get_clientsession(hass)
    try:
        async with asyncio.timeout(15):
            resp = await session.get(url, params={"token": token})
            if resp.status == 401:
                raise ValueError("invalid_auth")
            if resp.status != 200:
                raise ValueError("cannot_connect")
            data = await resp.json()
    except ValueError:
        raise
    except (TimeoutError, asyncio.TimeoutError) as err:
        raise ValueError("cannot_connect") from err
    except Exception as err:  # noqa: BLE001
        _LOGGER.debug("Validation failed: %s", err)
        raise ValueError("cannot_connect") from err
    if not isinstance(data, dict) or "status" not in data:
        raise ValueError("cannot_connect")
    return data


class NetdashConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for netdash."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            host = user_input[CONF_HOST].strip()
            token = user_input[CONF_TOKEN].strip()
            try:
                info = await _validate(self.hass, host, token)
            except ValueError as err:
                errors[CONF_HOST] = str(err)
            else:
                await self.async_set_unique_id(host.rstrip("/").lower())
                self._abort_if_unique_id_configured()
                title = info.get("pppoe_ip") or host
                return self.async_create_entry(
                    title=f"netdash ({title})",
                    data={CONF_HOST: host, CONF_TOKEN: token},
                )

        schema = vol.Schema(
            {
                vol.Required(CONF_HOST): str,
                vol.Required(CONF_TOKEN): str,
            }
        )
        return self.async_show_form(
            step_id="user",
            data_schema=schema,
            errors=errors,
            description_placeholders={
                "example": "http://192.168.1.10:8888",
            },
        )

    @staticmethod
    @callback
    def async_get_options_flow(
        config_entry: config_entries.ConfigEntry,
    ) -> NetdashOptionsFlow:
        return NetdashOptionsFlow()


class NetdashOptionsFlow(config_entries.OptionsFlow):
    """Options: polling interval."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)

        current = self.config_entry.options.get(
            "scan_interval", DEFAULT_SCAN_INTERVAL
        )
        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(
                {
                    vol.Required("scan_interval", default=current): vol.All(
                        int, vol.Range(min=MIN_SCAN_INTERVAL, max=MAX_SCAN_INTERVAL)
                    ),
                }
            ),
        )