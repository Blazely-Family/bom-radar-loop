"""A loaded radar: the loop camera and the latest-frame sensor."""

from __future__ import annotations

import io

from PIL import Image
from pytest_homeassistant_custom_component.common import MockConfigEntry

from homeassistant.components.camera import async_get_image
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er

from custom_components.bom_radar_loop.const import CONF_FRAMES, CONF_RADAR, DEFAULTS, DOMAIN

from .conftest import RADAR


async def test_loop_camera_and_sensor(hass: HomeAssistant, bom) -> None:
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="128 km Hobart (Mt Koonya)",
        unique_id=RADAR,
        data={CONF_RADAR: RADAR},
        options=dict(DEFAULTS),
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    reg = er.async_get(hass)
    ours = [e for e in reg.entities.values() if e.platform == DOMAIN]
    [camera] = [e.entity_id for e in ours if e.domain == "camera"]
    [sensor] = [e.entity_id for e in ours if e.domain == "sensor"]

    image = await async_get_image(hass, camera)
    assert image.content_type == "image/gif"
    gif = Image.open(io.BytesIO(image.content))
    assert gif.n_frames == DEFAULTS[CONF_FRAMES]

    assert hass.states.get(sensor).state == "2026-11-28T08:54:00+00:00"

    assert await hass.config_entries.async_unload(entry.entry_id)
