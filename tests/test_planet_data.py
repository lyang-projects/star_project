"""Unit tests for planet_data.load_solar_system_bodies()."""

import math
import unittest

from astropy.time import Time

from planet_data import PLANET_BODY_NAMES, load_solar_system_bodies

FIXED_OBSERVATION_TIME = Time("2026-01-01T00:00:00")


class LoadSolarSystemBodiesTests(unittest.TestCase):
    """Verifies the Sun and all 8 planets come back with sane positions."""

    def setUp(self):
        self.bodies = load_solar_system_bodies(FIXED_OBSERVATION_TIME)

    def test_returns_sun_plus_eight_planets(self):
        self.assertEqual(len(self.bodies), len(PLANET_BODY_NAMES) + 1)

    def test_sun_is_first_and_at_the_origin(self):
        sun = self.bodies[0]
        self.assertEqual(sun.name, "Sun")
        self.assertEqual((sun.x_au, sun.y_au, sun.z_au), (0.0, 0.0, 0.0))

    def test_earth_is_roughly_one_au_from_the_sun(self):
        earth = next(body for body in self.bodies if body.name == "Earth")
        distance_au = math.sqrt(earth.x_au**2 + earth.y_au**2 + earth.z_au**2)
        self.assertTrue(0.9 <= distance_au <= 1.1)

    def test_neptune_is_roughly_thirty_au_from_the_sun(self):
        neptune = next(body for body in self.bodies if body.name == "Neptune")
        distance_au = math.sqrt(neptune.x_au**2 + neptune.y_au**2 + neptune.z_au**2)
        self.assertTrue(29.0 <= distance_au <= 31.0)


if __name__ == "__main__":
    unittest.main()
