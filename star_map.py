"""Opens an interactive 3D map of the Sun and the 8 planets.

Run this file directly to open the map in a browser window. Drag to rotate,
scroll to zoom, and hover a planet to see its distance from the Sun.
"""

import math

import plotly.graph_objects as go

from logger import get_logger
from planet_data import load_solar_system_bodies

SUN_MARKER_SIZE = 18
PLANET_MARKER_SIZE = 8
SUN_COLOR = "#ffd700"
PLANET_COLOR = "#f5f2e8"

SCENE_BACKGROUND_COLOR = "#000010"
AXIS_UNIT_LABEL = "AU"
LABEL_POSITION = "top center"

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


def _build_axis_config(axis_label, axis_half_range_au):
    """Build one 3D axis's layout config: no grid, no background pane, no
    axis line, no tick number labels, and no hover spike lines -- leaves a
    plain black scene with just the axis title for orientation.

    The range is fixed to +/- axis_half_range_au (the same value on every
    axis) so the Sun, at (0, 0, 0), sits exactly at the center of the view.
    Without this, Plotly auto-fits the range to the planets' current
    positions, which aren't symmetric around the Sun -- so zooming/orbiting
    would drift around an off-center point instead of staying anchored on it.
    """
    return dict(
        title=f"{axis_label} ({AXIS_UNIT_LABEL})",
        range=[-axis_half_range_au, axis_half_range_au],
        showgrid=False,
        showbackground=False,
        zeroline=False,
        showline=False,
        showticklabels=False,
        showspikes=False,
        color="white",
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
            color=[SUN_COLOR if body.name == "Sun" else PLANET_COLOR for body in bodies],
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
            xaxis=_build_axis_config("X", axis_half_range_au),
            yaxis=_build_axis_config("Y", axis_half_range_au),
            zaxis=_build_axis_config("Z", axis_half_range_au),
            bgcolor=SCENE_BACKGROUND_COLOR,
            aspectmode="cube",
            camera=dict(center=dict(x=0, y=0, z=0)),
        ),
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
