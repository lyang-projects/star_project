"""Computes current solar system planet positions using Astropy's ephemeris.

Positions are heliocentric (Sun-centered) in astronomical units (AU),
computed with Astropy's builtin low-precision ephemeris -- accurate enough
for a visual map, and needs no internet connection or extra dependency.
"""

from dataclasses import dataclass

import astropy.units as u
from astropy.coordinates import get_body_barycentric, solar_system_ephemeris
from astropy.time import Time

SUN_BODY_NAME = "sun"
PLANET_BODY_NAMES = [
    "mercury", "venus", "earth", "mars", "jupiter", "saturn", "uranus", "neptune",
]

# Ships with astropy itself -- no download or internet access needed, unlike
# the higher-precision JPL kernels.
EPHEMERIS_NAME = "builtin"


@dataclass(frozen=True)
class Planet:
    """A solar system body's display name and heliocentric position in AU."""

    name: str
    x_au: float
    y_au: float
    z_au: float


def _heliocentric_position_au(body_name, sun_position, observation_time):
    """Return a body's position in AU relative to the Sun.

    get_body_barycentric gives positions relative to the solar system
    barycenter, which is offset slightly from the Sun's center -- subtracting
    the Sun's own position converts that to Sun-centered coordinates.
    """
    body_position = get_body_barycentric(body_name, observation_time)
    offset_from_sun = body_position - sun_position
    return (
        offset_from_sun.x.to(u.au).value,
        offset_from_sun.y.to(u.au).value,
        offset_from_sun.z.to(u.au).value,
    )


def load_solar_system_bodies(observation_time=None):
    """Return the Sun and the 8 planets as Planet records, Sun-centered.

    observation_time defaults to the current time; passing an explicit Time
    makes the result reproducible for testing.
    """
    observation_time = observation_time or Time.now()

    with solar_system_ephemeris.set(EPHEMERIS_NAME):
        sun_position = get_body_barycentric(SUN_BODY_NAME, observation_time)
        bodies = [Planet(name="Sun", x_au=0.0, y_au=0.0, z_au=0.0)]
        for body_name in PLANET_BODY_NAMES:
            x_au, y_au, z_au = _heliocentric_position_au(
                body_name, sun_position, observation_time
            )
            bodies.append(Planet(name=body_name.title(), x_au=x_au, y_au=y_au, z_au=z_au))
        return bodies
