"""Fetch BoM's radar frames and rebuild the loop on a schedule."""

from __future__ import annotations

import asyncio
from dataclasses import dataclass
from datetime import datetime, timedelta
import logging
from typing import Any

import aiohttp

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .const import (
    BASE_URL,
    CONF_FRAME_MS,
    CONF_FRAMES,
    CONF_HOLD_MS,
    CONF_RADAR,
    CONF_REFRESH_MINUTES,
    DEFAULTS,
    DOMAIN,
    LAYER_MAX_AGE,
    OVER_LAYERS,
    UNDER_LAYERS,
)
from .loop import LoopPage, build_gif, frame_time, parse_loop_page

_LOGGER = logging.getLogger(__name__)

TIMEOUT = aiohttp.ClientTimeout(total=20)
HEADERS = {"User-Agent": "Mozilla/5.0 (Home Assistant BoM radar loop)"}


@dataclass
class RadarLoop:
    """The latest loop and what it was built from."""

    gif: bytes
    latest: datetime
    frames: int


async def fetch_loop_page(session: aiohttp.ClientSession, radar: str) -> LoopPage:
    """Fetch and read one radar's loop page."""
    async with session.get(
        f"{BASE_URL}/products/{radar}.loop.shtml", headers=HEADERS, timeout=TIMEOUT
    ) as resp:
        resp.raise_for_status()
        return parse_loop_page(radar, await resp.text(encoding="latin-1"))


async def _fetch(session: aiohttp.ClientSession, url: str) -> bytes:
    async with session.get(url, headers=HEADERS, timeout=TIMEOUT) as resp:
        resp.raise_for_status()
        return await resp.read()


class RadarLoopCoordinator(DataUpdateCoordinator[RadarLoop]):
    """Rebuilds one radar's loop every refresh interval."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        options: dict[str, Any] = {**DEFAULTS, **entry.options}
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=f"{DOMAIN} {entry.data[CONF_RADAR]}",
            update_interval=timedelta(minutes=int(options[CONF_REFRESH_MINUTES])),
        )
        self.radar: str = entry.data[CONF_RADAR]
        self.frame_count = int(options[CONF_FRAMES])
        self.frame_ms = int(options[CONF_FRAME_MS])
        self.hold_ms = int(options[CONF_HOLD_MS])
        self._session = async_get_clientsession(hass)
        self._layers: tuple[list[bytes], list[bytes]] | None = None
        self._layers_at: datetime | None = None
        self._frames: dict[str, bytes] = {}

    async def _layers_for(self) -> tuple[list[bytes], list[bytes]]:
        now = dt_util.utcnow()
        if self._layers is None or self._layers_at is None or now - self._layers_at > LAYER_MAX_AGE:
            base = f"{BASE_URL}/products/radar_transparencies/{self.radar}"
            under = await asyncio.gather(*(_fetch(self._session, f"{base}.{n}.png") for n in UNDER_LAYERS))
            over = await asyncio.gather(*(_fetch(self._session, f"{base}.{n}.png") for n in OVER_LAYERS))
            self._layers = (list(under), list(over))
            self._layers_at = now
        return self._layers

    async def _async_update_data(self) -> RadarLoop:
        try:
            page = await fetch_loop_page(self._session, self.radar)
            paths = page.frames[-self.frame_count :]
            if not paths:
                raise UpdateFailed(f"BoM lists no frames for {self.radar}")
            under, over = await self._layers_for()
            # Frames never change once published, so only new ones are fetched.
            missing = [p for p in paths if p not in self._frames]
            fetched = await asyncio.gather(*(_fetch(self._session, f"{BASE_URL}{p}") for p in missing))
            self._frames = {p: self._frames.get(p) or fetched[missing.index(p)] for p in paths}
        except (aiohttp.ClientError, TimeoutError) as err:
            raise UpdateFailed(f"BoM radar {self.radar}: {err}") from err

        frames = [(frame_time(p), self._frames[p]) for p in paths]
        gif = await self.hass.async_add_executor_job(
            build_gif,
            under,
            over,
            frames,
            dt_util.get_default_time_zone(),
            self.frame_ms,
            self.hold_ms,
        )
        return RadarLoop(gif=gif, latest=frames[-1][0], frames=len(frames))
