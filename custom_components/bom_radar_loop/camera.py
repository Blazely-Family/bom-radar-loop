"""The radar loop as a camera: an animated GIF, served from memory."""

from __future__ import annotations

from homeassistant.components.camera import Camera
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import RadarLoopConfigEntry
from .coordinator import RadarLoopCoordinator
from .entity import RadarLoopEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: RadarLoopConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Add the loop camera."""
    async_add_entities([RadarLoopCamera(entry.runtime_data)])


class RadarLoopCamera(RadarLoopEntity, Camera):
    """The latest frames, looping, with local times stamped on."""

    _attr_translation_key = "loop"

    def __init__(self, coordinator: RadarLoopCoordinator) -> None:
        RadarLoopEntity.__init__(self, coordinator, "loop")
        Camera.__init__(self)
        self.content_type = "image/gif"

    async def async_camera_image(
        self, width: int | None = None, height: int | None = None
    ) -> bytes | None:
        """The loop GIF; browsers animate it themselves."""
        data = self.coordinator.data
        return data.gif if data else None
