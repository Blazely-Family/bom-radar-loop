"""Config and options flows: one entry per radar."""

from __future__ import annotations

import re
from typing import Any

import aiohttp
import voluptuous as vol

from homeassistant.config_entries import ConfigEntry, ConfigFlow, ConfigFlowResult, OptionsFlow
from homeassistant.core import callback
from homeassistant.helpers import selector
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .const import (
    CONF_FRAME_MS,
    CONF_FRAMES,
    CONF_HOLD_MS,
    CONF_RADAR,
    CONF_REFRESH_MINUTES,
    DEFAULT_RADAR,
    DEFAULTS,
    DOMAIN,
    RADAR_PATTERN,
)
from .coordinator import fetch_loop_page


def _number(minimum: int, maximum: int, step: int, unit: str) -> selector.NumberSelector:
    return selector.NumberSelector(
        selector.NumberSelectorConfig(
            min=minimum,
            max=maximum,
            step=step,
            unit_of_measurement=unit,
            mode=selector.NumberSelectorMode.BOX,
        )
    )


def _options_schema(values: dict[str, Any]) -> vol.Schema:
    v = {**DEFAULTS, **values}
    return vol.Schema(
        {
            vol.Required(CONF_FRAMES, default=v[CONF_FRAMES]): _number(2, 20, 1, "frames"),
            vol.Required(CONF_FRAME_MS, default=v[CONF_FRAME_MS]): _number(100, 3000, 50, "ms"),
            vol.Required(CONF_HOLD_MS, default=v[CONF_HOLD_MS]): _number(0, 10000, 100, "ms"),
            vol.Required(CONF_REFRESH_MINUTES, default=v[CONF_REFRESH_MINUTES]): _number(1, 60, 1, "min"),
        }
    )


def _ints(data: dict[str, Any]) -> dict[str, int]:
    """Number selectors hand back floats; keep whole numbers."""
    return {k: int(data[k]) for k in DEFAULTS}


class RadarLoopConfigFlow(ConfigFlow, domain=DOMAIN):
    """Add a radar by its BoM product id."""

    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            radar = user_input[CONF_RADAR].strip().upper()
            if not re.match(RADAR_PATTERN, radar):
                errors[CONF_RADAR] = "invalid_radar"
            else:
                await self.async_set_unique_id(radar)
                self._abort_if_unique_id_configured()
                try:
                    page = await fetch_loop_page(async_get_clientsession(self.hass), radar)
                except aiohttp.ClientResponseError as err:
                    errors[CONF_RADAR] = "unknown_radar" if err.status == 404 else "cannot_connect"
                except (aiohttp.ClientError, TimeoutError):
                    errors["base"] = "cannot_connect"
                else:
                    if not page.frames:
                        errors[CONF_RADAR] = "no_frames"
                    else:
                        return self.async_create_entry(
                            title=page.title,
                            data={CONF_RADAR: radar},
                            options=dict(DEFAULTS),
                        )
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {vol.Required(CONF_RADAR, default=DEFAULT_RADAR): selector.TextSelector()}
            ),
            errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        return RadarLoopOptionsFlow()


class RadarLoopOptionsFlow(OptionsFlow):
    """Frames, speed and refresh interval."""

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            return self.async_create_entry(data=_ints(user_input))
        return self.async_show_form(
            step_id="init", data_schema=_options_schema(dict(self.config_entry.options))
        )
