"""Builds a fixed galaxy backdrop image for the page behind the 3D scene.

Generated as plain SVG text (no image-library dependency): an SVG noise
filter produces the swirling nebula pattern, colorized to the same palette
used previously, then base64-encoded as a data URI Plotly can display via
layout.images. Being a page-level image rather than a 3D trace, it stays
fixed in place regardless of how the scene is rotated or zoomed.
"""

import base64

# Color stops for the nebula gradient, darkest to brightest region. Reused
# to build the SVG color lookup tables below, so there's one place that
# defines "the galaxy palette."
GALAXY_COLORSCALE = [
    "#03000a",
    "#000000",
    "#000000",
    "#080008",
    "#020202",
]

# Size of the generated image, in pixels. Plotly stretches it to fill the
# page, so this only needs to be large enough to avoid visible blurring.
IMAGE_WIDTH_PX = 1024
IMAGE_HEIGHT_PX = 1024

# Controls the scale and complexity of the noise pattern: lower frequency
# means larger cloud-like blobs, more octaves means finer added detail.
TURBULENCE_BASE_FREQUENCY = 0.012
TURBULENCE_OCTAVES = 4
TURBULENCE_SEED = 7

SVG_TEMPLATE = """\
<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}">
  <filter id="nebula" x="0" y="0" width="100%" height="100%">
    <feTurbulence type="fractalNoise" baseFrequency="{base_frequency}"
                  numOctaves="{octaves}" seed="{seed}" result="turbulence"/>
    <feColorMatrix in="turbulence" type="saturate" values="0" result="grayNoise"/>
    <feComponentTransfer in="grayNoise" result="colored">
      <feFuncR type="table" tableValues="{red_table}"/>
      <feFuncG type="table" tableValues="{green_table}"/>
      <feFuncB type="table" tableValues="{blue_table}"/>
    </feComponentTransfer>
  </filter>
  <rect width="100%" height="100%" filter="url(#nebula)"/>
</svg>
"""


def _hex_color_to_unit_rgb(hex_color):
    """Convert "#RRGGBB" into (r, g, b) floats in the 0-1 range SVG expects."""
    red, green, blue = (int(hex_color[index : index + 2], 16) for index in (1, 3, 5))
    return red / 255, green / 255, blue / 255


def _build_channel_table(channel_index):
    """Build the tableValues string for one color channel (0=R, 1=G, 2=B).

    feFuncR/G/B type="table" linearly interpolates between these values
    across the input's 0-1 range, so passing each palette stop's component
    in order reproduces the same gradient used elsewhere in the app.
    """
    channel_values = (
        _hex_color_to_unit_rgb(hex_color)[channel_index] for hex_color in GALAXY_COLORSCALE
    )
    return " ".join(f"{value:.4f}" for value in channel_values)


def _build_nebula_svg_markup():
    """Build the full SVG document as a string."""
    return SVG_TEMPLATE.format(
        width=IMAGE_WIDTH_PX,
        height=IMAGE_HEIGHT_PX,
        base_frequency=TURBULENCE_BASE_FREQUENCY,
        octaves=TURBULENCE_OCTAVES,
        seed=TURBULENCE_SEED,
        red_table=_build_channel_table(0),
        green_table=_build_channel_table(1),
        blue_table=_build_channel_table(2),
    )


def build_galaxy_background_image_source():
    """Return the nebula backdrop as a base64 SVG data URI for layout.images."""
    svg_markup = _build_nebula_svg_markup()
    encoded_svg = base64.b64encode(svg_markup.encode("utf-8")).decode("ascii")
    return f"data:image/svg+xml;base64,{encoded_svg}"
