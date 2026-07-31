"""Opens an interactive 3D map of the Sun and the 8 planets.

Run this file directly to open the map in a browser window. Drag to rotate,
scroll to zoom, and hover a planet to see its distance from the Sun.
"""

import math

import plotly.graph_objects as go

from galaxy_background import build_galaxy_background_image_source
from logger import get_logger
from planet_data import load_solar_system_bodies

SUN_MARKER_SIZE = 18
PLANET_MARKER_SIZE = 8
SUN_COLOR = "#ffd700"

# Approximate real color of each planet, used for its marker.
PLANET_COLORS = {
    "Mercury": "#9c9c9c",
    "Venus": "#e8cda2",
    "Earth": "#4d7ea8",
    "Mars": "#c1440e",
    "Jupiter": "#d8ae70",
    "Saturn": "#e3c98f",
    "Uranus": "#9fe0e0",
    "Neptune": "#3454d1",
}

SCENE_BACKGROUND_COLOR = "#000010"
# The 3D scene's own background has to be transparent so the page-level
# galaxy image (added via layout.images) shows through behind it instead of
# being painted over.
TRANSPARENT_SCENE_COLOR = "rgba(0,0,0,0)"
LABEL_POSITION = "top center"

# Positions the galaxy image to fill the entire page, behind every trace,
# so it stays fixed on screen regardless of how the 3D scene is rotated.
BACKGROUND_IMAGE_LAYOUT = dict(
    xref="paper",
    yref="paper",
    x=0,
    y=1,
    sizex=1,
    sizey=1,
    xanchor="left",
    yanchor="top",
    sizing="stretch",
    layer="below",
)

# Extra headroom beyond the farthest body's distance, so its marker/label
# isn't pinned right at the edge of the view.
AXIS_RANGE_PADDING_FACTOR = 1.1

logger = get_logger(__name__)


def _distance_from_sun_au(body):
    """Straight-line distance of a body from the Sun, in AU."""
    return math.sqrt(body.x_au**2 + body.y_au**2 + body.z_au**2)


def _build_hover_text(body):
    """Build the text shown when a user hovers over a body's marker."""
    return f"{body.name}<br>Distance from Sun: {_distance_from_sun_au(body):.2f} AU"


def _build_axis_config(axis_half_range_au):
    """Build one 3D axis's layout config: no grid, no background pane, no
    axis line, no title, no tick number labels, and no hover spike lines --
    leaves a plain black scene with nothing but the plotted bodies.

    The range is fixed to +/- axis_half_range_au (the same value on every
    axis) so the Sun, at (0, 0, 0), sits exactly at the center of the view.
    Without this, Plotly auto-fits the range to the planets' current
    positions, which aren't symmetric around the Sun -- so zooming/orbiting
    would drift around an off-center point instead of staying anchored on it.
    """
    return dict(
        title="",
        range=[-axis_half_range_au, axis_half_range_au],
        showgrid=False,
        showbackground=False,
        zeroline=False,
        showline=False,
        showticklabels=False,
        showspikes=False,
    )


def _compute_axis_half_range_au(bodies):
    """Largest coordinate magnitude among all bodies, padded -- used as the
    shared symmetric range for every axis (see _build_axis_config)."""
    max_coordinate_au = max(
        abs(coordinate) for body in bodies for coordinate in (body.x_au, body.y_au, body.z_au)
    )
    return max_coordinate_au * AXIS_RANGE_PADDING_FACTOR


def build_solar_system_figure(bodies):
    """Build the Plotly figure containing the Sun and planets as a labeled 3D scatter."""
    axis_half_range_au = _compute_axis_half_range_au(bodies)

    scatter = go.Scatter3d(
        x=[body.x_au for body in bodies],
        y=[body.y_au for body in bodies],
        z=[body.z_au for body in bodies],
        mode="markers+text",
        marker=dict(
            size=[SUN_MARKER_SIZE if body.name == "Sun" else PLANET_MARKER_SIZE for body in bodies],
            color=[SUN_COLOR if body.name == "Sun" else PLANET_COLORS[body.name] for body in bodies],
            opacity=0.9,
        ),
        text=[body.name for body in bodies],
        textposition=LABEL_POSITION,
        textfont=dict(color="white"),
        hovertext=[_build_hover_text(body) for body in bodies],
        hoverinfo="text",
    )

    figure = go.Figure(data=[scatter])
    figure.update_layout(
        title="Solar System Map",
        scene=dict(
            xaxis=_build_axis_config(axis_half_range_au),
            yaxis=_build_axis_config(axis_half_range_au),
            zaxis=_build_axis_config(axis_half_range_au),
            bgcolor=TRANSPARENT_SCENE_COLOR,
            aspectmode="cube",
            camera=dict(center=dict(x=0, y=0, z=0)),
        ),
        images=[dict(source=build_galaxy_background_image_source(), **BACKGROUND_IMAGE_LAYOUT)],
        paper_bgcolor=SCENE_BACKGROUND_COLOR,
        font=dict(color="white"),
    )
    return figure


def main():
    """Compute current planet positions and open them as an interactive 3D map."""
    logger.info("Computing solar system positions")
    bodies = load_solar_system_bodies()
    logger.info("Loaded %d bodies (Sun + planets)", len(bodies))

    figure = build_solar_system_figure(bodies)
    logger.info("Opening interactive solar system map")
    figure.show()


if __name__ == "__main__":
    main()
