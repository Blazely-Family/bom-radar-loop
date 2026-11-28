"""Pure helpers: read BoM's loop page and stack frames into an animated GIF.

No Home Assistant imports, so they are easy to test. Uses Pillow, which
Home Assistant core already ships.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import UTC, datetime, tzinfo
import html
import io
import re

from PIL import Image, ImageDraw, ImageFont

LABEL_BACKGROUND = (28, 29, 33, 220)
LABEL_TEXT = (234, 235, 238, 255)


@dataclass(frozen=True)
class LoopPage:
    """What the radar's loop page lists."""

    title: str
    frames: list[str]  # paths such as /radar/IDR763.T.202611280829.png, oldest first


def parse_loop_page(radar: str, page: str) -> LoopPage:
    """Read the title and frame paths from BoM's loop page for one radar."""
    match = re.search(r"<title>([^<]*)</title>", page, re.IGNORECASE)
    title = html.unescape(match.group(1)).strip() if match else ""
    title = re.sub(r"\s*Radar Loop$", "", title, flags=re.IGNORECASE) or radar
    names = set(re.findall(rf"/radar/{re.escape(radar)}\.T\.\d{{12}}\.png", page))
    return LoopPage(title=title, frames=sorted(names))


def frame_time(path: str) -> datetime:
    """The UTC time in a frame's file name."""
    stamp = re.search(r"\.T\.(\d{12})\.png$", path)
    if not stamp:
        raise ValueError(f"not a radar frame: {path}")
    return datetime.strptime(stamp.group(1), "%Y%m%d%H%M").replace(tzinfo=UTC)


def _image(data: bytes) -> Image.Image:
    return Image.open(io.BytesIO(data)).convert("RGBA")


def _stack(layers: Sequence[bytes]) -> Image.Image | None:
    out: Image.Image | None = None
    for data in layers:
        img = _image(data)
        out = img if out is None else Image.alpha_composite(out, img.resize(out.size))
    return out


def _font(size: int) -> ImageFont.ImageFont | ImageFont.FreeTypeFont:
    try:
        return ImageFont.load_default(size=size)
    except TypeError:  # Pillow before 10.1 has no sized default font
        return ImageFont.load_default()


def _label(frame: Image.Image, text: str) -> None:
    draw = ImageDraw.Draw(frame)
    font = _font(max(12, frame.height // 30))
    left, top, right, bottom = draw.textbbox((0, 0), text, font=font)
    width, height = right - left, bottom - top
    # Above BoM's own UTC stamp line along the bottom edge.
    x, y = 10, frame.height - height - frame.height // 12
    draw.rectangle((x - 6, y - 6, x + width + 6, y + height + 8), fill=LABEL_BACKGROUND)
    draw.text((x, y - top), text, font=font, fill=LABEL_TEXT)


def time_label(when: datetime, zone: tzinfo) -> str:
    """Local time for a frame's label, e.g. 5:04 pm."""
    local = when.astimezone(zone)
    return f"{local.hour % 12 or 12}:{local.minute:02d} {'am' if local.hour < 12 else 'pm'}"


def build_gif(
    under: Sequence[bytes],
    over: Sequence[bytes],
    frames: Sequence[tuple[datetime, bytes]],
    zone: tzinfo,
    frame_ms: int,
    hold_ms: int,
) -> bytes:
    """Stack each rain frame between the map layers and loop them as a GIF."""
    if not frames:
        raise ValueError("no frames")
    base = _stack(under)
    top = _stack(over)
    images: list[Image.Image] = []
    for when, data in frames:
        rain = _image(data)
        frame = rain if base is None else Image.alpha_composite(base.resize(rain.size), rain)
        if top is not None:
            frame = Image.alpha_composite(frame, top.resize(frame.size))
        _label(frame, time_label(when, zone))
        images.append(frame.convert("RGB").convert("P", palette=Image.Palette.ADAPTIVE, colors=255))
    durations = [frame_ms] * (len(images) - 1) + [max(frame_ms, hold_ms)]
    out = io.BytesIO()
    images[0].save(
        out,
        format="GIF",
        save_all=True,
        append_images=images[1:],
        duration=durations,
        loop=0,
        disposal=1,
    )
    return out.getvalue()
