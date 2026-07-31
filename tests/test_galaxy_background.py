"""Unit tests for galaxy_background.build_galaxy_background_image_source()."""

import base64
import unittest

from galaxy_background import GALAXY_COLORSCALE, build_galaxy_background_image_source


class BuildGalaxyBackgroundImageSourceTests(unittest.TestCase):
    """Verifies the nebula backdrop encodes as a well-formed SVG data URI."""

    def setUp(self):
        self.data_uri = build_galaxy_background_image_source()

    def test_returns_an_svg_data_uri(self):
        self.assertTrue(self.data_uri.startswith("data:image/svg+xml;base64,"))

    def test_decoded_content_is_valid_svg_markup(self):
        encoded_svg = self.data_uri.removeprefix("data:image/svg+xml;base64,")
        decoded_svg = base64.b64decode(encoded_svg).decode("utf-8")
        self.assertIn("<svg", decoded_svg)
        self.assertIn("feTurbulence", decoded_svg)

    def test_color_tables_include_every_palette_stop(self):
        encoded_svg = self.data_uri.removeprefix("data:image/svg+xml;base64,")
        decoded_svg = base64.b64decode(encoded_svg).decode("utf-8")
        # Each palette stop's red component (as a 0-1 fraction) should show
        # up somewhere in the generated color tables.
        for hex_color in GALAXY_COLORSCALE:
            red_fraction = int(hex_color[1:3], 16) / 255
            self.assertIn(f"{red_fraction:.4f}", decoded_svg)


if __name__ == "__main__":
    unittest.main()
