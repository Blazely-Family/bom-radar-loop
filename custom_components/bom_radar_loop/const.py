"""Constants for BoM radar loop."""

from __future__ import annotations

from datetime import timedelta

DOMAIN = "bom_radar_loop"

BASE_URL = "https://reg.bom.gov.au"

CONF_RADAR = "radar"
CONF_FRAMES = "frames"
CONF_FRAME_MS = "frame_ms"
CONF_HOLD_MS = "hold_ms"
CONF_REFRESH_MINUTES = "refresh_minutes"

DEFAULT_RADAR = "IDR763"
DEFAULTS = {
    CONF_FRAMES: 6,
    CONF_FRAME_MS: 500,
    CONF_HOLD_MS: 2000,
    CONF_REFRESH_MINUTES: 5,
}

# Map layers BoM publishes for every radar: drawn under the rain, then over it.
UNDER_LAYERS = ("background", "topography")
OVER_LAYERS = ("range", "locations")

# The map layers rarely change, so they are fetched again only this often.
LAYER_MAX_AGE = timedelta(hours=24)

RADAR_PATTERN = r"^IDR\d{3}$"
