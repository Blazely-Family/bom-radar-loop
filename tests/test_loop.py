"""The page parsing and GIF building helpers."""

from __future__ import annotations

from datetime import UTC, datetime
import io
from zoneinfo import ZoneInfo

from PIL import Image
import pytest

from custom_components.bom_radar_loop.loop import (
    build_gif,
    frame_time,
    parse_loop_page,
    time_label,
)

from .conftest import FRAMES, PAGE, RADAR, png

HOBART = ZoneInfo("Australia/Hobart")


def test_parse_loop_page() -> None:
    page = parse_loop_page(RADAR, PAGE)
    assert page.title == "128 km Hobart (Mt Koonya)"
    assert page.frames == FRAMES


def test_parse_ignores_other_radars() -> None:
    page = parse_loop_page("IDR764", PAGE)
    assert page.frames == []
    assert page.title == "128 km Hobart (Mt Koonya)"


def test_frame_time() -> None:
    assert frame_time(FRAMES[0]) == datetime(2026, 11, 28, 8, 24, tzinfo=UTC)
    with pytest.raises(ValueError):
        frame_time("/radar/IDR763.gif")


def test_time_label_is_local() -> None:
    # 08:24 UTC is 7:24 pm in Hobart during daylight saving.
    assert time_label(datetime(2026, 11, 28, 8, 24, tzinfo=UTC), HOBART) == "7:24 pm"
    assert time_label(datetime(2026, 11, 28, 0, 5, tzinfo=UTC), HOBART) == "11:05 am"


def test_build_gif_loops_every_frame() -> None:
    frames = [(frame_time(p), png((30, 60, 220, 160))) for p in FRAMES[-3:]]
    gif = build_gif(
        [png((200, 180, 120, 255))], [png((0, 0, 0, 0))], frames, HOBART, 400, 1500
    )
    img = Image.open(io.BytesIO(gif))
    assert img.format == "GIF"
    assert img.n_frames == 3
    assert img.info.get("loop") == 0
    durations = []
    for i in range(img.n_frames):
        img.seek(i)
        durations.append(img.info["duration"])
    assert durations == [400, 400, 1500]


def test_build_gif_needs_frames() -> None:
    with pytest.raises(ValueError):
        build_gif([], [], [], HOBART, 500, 2000)
