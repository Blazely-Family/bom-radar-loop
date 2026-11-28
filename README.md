# BoM Radar Loop

An animated Bureau of Meteorology rain radar loop for Home Assistant, as a
camera entity. Home Assistant fetches the frames itself, so wall panels and
tablets without internet access still show a moving radar.

Every refresh it reads the radar's loop page on `reg.bom.gov.au`, fetches any
new frames and the radar's map layers (background, topography, range rings,
place names), stacks them, stamps each frame with its local time and serves
the result as a looping GIF. Nothing is written to disk and nothing extra is
installed: it uses Pillow, which Home Assistant already ships.

## Install

Marketplace → custom repositories → add this repository's URL as an
**Integration**, download it, then restart Home Assistant.

## Set up

Settings → Devices & services → Add integration → **BoM Radar Loop**, then
enter the radar's product id: the `IDR…` code in the address of its BoM radar
page, for example `IDR763` for Hobart (Mt Koonya) at 128 km. Add the
integration again for more radars.

**Configure** changes the loop:

| Option | Default | Meaning |
| --- | --- | --- |
| Frames | 6 | How many of the most recent frames to loop. |
| Frame time | 500 ms | How long each frame shows. |
| Hold on the newest frame | 2000 ms | How long the newest frame stays before the loop restarts. |
| Refresh interval | 5 min | How often to fetch new frames and rebuild the loop. |

## Entities

Each radar is a device, "BoM radar" plus the radar's name, with:

- **Loop** (camera): the animated loop. Show it with a picture entity card
  (`camera_view: auto`); browsers animate the GIF themselves.
- **Latest frame** (sensor, diagnostic): when BoM published the newest frame.
  If it stops moving, BoM has stopped publishing.

Radar images are © Bureau of Meteorology. This integration only fetches
public images for display in your own Home Assistant.
