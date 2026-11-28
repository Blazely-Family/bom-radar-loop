"""Adding a radar and changing its loop."""

from __future__ import annotations

from homeassistant.config_entries import SOURCE_USER
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType

from custom_components.bom_radar_loop.const import (
    BASE_URL,
    CONF_FRAME_MS,
    CONF_FRAMES,
    CONF_HOLD_MS,
    CONF_RADAR,
    CONF_REFRESH_MINUTES,
    DEFAULTS,
    DOMAIN,
)

from .conftest import RADAR


async def test_add_radar(hass: HomeAssistant, bom) -> None:
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
    assert result["type"] is FlowResultType.FORM
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_RADAR: " idr763 "}
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "128 km Hobart (Mt Koonya)"
    assert result["data"] == {CONF_RADAR: RADAR}
    assert result["options"] == DEFAULTS
    await hass.async_block_till_done()


async def test_bad_radar_id(hass: HomeAssistant) -> None:
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_RADAR: "Hobart"}
    )
    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {CONF_RADAR: "invalid_radar"}


async def test_unknown_radar(hass: HomeAssistant, aioclient_mock) -> None:
    aioclient_mock.get(f"{BASE_URL}/products/IDR999.loop.shtml", status=404)
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_RADAR: "IDR999"}
    )
    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {CONF_RADAR: "unknown_radar"}


async def test_options(hass: HomeAssistant, bom) -> None:
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_RADAR: RADAR}
    )
    await hass.async_block_till_done()
    entry = result["result"]
    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert result["type"] is FlowResultType.FORM
    result = await hass.config_entries.options.async_configure(
        result["flow_id"],
        {CONF_FRAMES: 4.0, CONF_FRAME_MS: 300.0, CONF_HOLD_MS: 1000.0, CONF_REFRESH_MINUTES: 10.0},
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert entry.options == {
        CONF_FRAMES: 4,
        CONF_FRAME_MS: 300,
        CONF_HOLD_MS: 1000,
        CONF_REFRESH_MINUTES: 10,
    }
    await hass.async_block_till_done()
