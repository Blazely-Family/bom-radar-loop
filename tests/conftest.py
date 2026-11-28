"""Fixtures for BoM radar loop tests."""

from __future__ import annotations

import io

from PIL import Image
import pytest

from custom_components.bom_radar_loop.const import BASE_URL, OVER_LAYERS, UNDER_LAYERS

RADAR = "IDR763"
FRAMES = [f"/radar/{RADAR}.T.2026112808{m:02d}.png" for m in (24, 29, 34, 39, 44, 49, 54)]
PAGE = (
    "<html><head><title>128 km Hobart (Mt Koonya) Radar Loop</title></head><body><script>\n"
    "theImageNames = new Array();\n"
    + "".join(f'theImageNames[{i}] = "{p}";\n' for i, p in enumerate(FRAMES))
    + "</script></body></html>"
)


def png(color: tuple[int, int, int, int], size: tuple[int, int] = (64, 64)) -> bytes:
    """A flat PNG of one colour."""
    out = io.BytesIO()
    Image.new("RGBA", size, color).save(out, format="PNG")
    return out.getvalue()


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):
    """Load custom_components/ in every test."""
    yield


@pytest.fixture
def bom(aioclient_mock):
    """BoM's loop page, map layers and frames for one radar."""
    aioclient_mock.get(f"{BASE_URL}/products/{RADAR}.loop.shtml", text=PAGE)
    for name in UNDER_LAYERS + OVER_LAYERS:
        aioclient_mock.get(
            f"{BASE_URL}/products/radar_transparencies/{RADAR}.{name}.png",
            content=png((200, 180, 120, 255) if name == "background" else (0, 0, 0, 0)),
        )
    for path in FRAMES:
        aioclient_mock.get(f"{BASE_URL}{path}", content=png((30, 60, 220, 160)))
    return aioclient_mock
