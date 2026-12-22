# myoo-ignore: comments-in-file-header
"""Chevron boards on the outside of every bend in the void, held up by floating stone.

There is no ground or skyline out there to show where the road goes, and a crest hides the bend behind it. The boards
hang above the shoulder, clear of the karts and high enough to show over every crest from 150 m before it.
"""
import numpy as np

from .the_junction_stone import GOLD, UP, isle, mesh, polygon

# Everything is in the layout's design metres, twice those of the finished track.
STEP = 5.0
STRAIGHT = 1 / 260  # curvature below which the road counts as straight
MIN_TURN = np.radians(20)
SPACING = 42.0
READ_FROM = 72.0  # a board faces the road this far before it
HEIGHT = 16.0
HALF_WIDTH, HALF_HEIGHT = 6.4, 3.9
OUTSIDE = 4.5
HALL_SIDE = 13.5  # between the pillars of the Hall of Worlds and the middle of the road
BOARDS_PER_MESH = 4


def _bends(road, start: float, end: float) -> list[tuple[float, float, int]]:
    """Stretches that turn one way by MIN_TURN or more, as (from, to, 1 for right or -1 for left)."""
    d = np.arange(start, end, STEP)
    bend = np.convolve(road.spline.curvature(d), np.ones(5) / 5, mode="same")
    way = np.where(np.abs(bend) < STRAIGHT, 0, np.sign(bend)).astype(int)
    edges = np.flatnonzero(np.diff(way)) + 1
    found = []
    for a, b in zip(np.r_[0, edges], np.r_[edges, len(d)]):
        if way[a] and np.abs(bend[a:b].sum() * STEP) >= MIN_TURN:
            found.append((float(d[a]), float(d[b - 1]), int(way[a])))
    return found


def _board(m, rng, c: np.ndarray, look: np.ndarray, way: int) -> None:
    """A dark plate in a brass frame with 2 glowing chevrons. look is where the driver who reads it is heading."""
    across = np.cross(UP, look)
    m.box(1, c, across * HALF_WIDTH, UP * HALF_HEIGHT, look * .45, uv_scale=8)
    m.box(0, c - look * .3, across * (HALF_WIDTH - .5), UP * (HALF_HEIGHT - .5), look * .35, uv_scale=8)
    face = c - look * .72
    for x in (-3.9, .5):
        for up in (-1, 1):
            corners = ((x, 2.8), (x + 1.9, 2.8), (x + 4, 0), (x + 2.1, 0))
            polygon(m, 2, [face + across * (way * u) + UP * (up * v) for u, v in corners], -look, col=GOLD)
    isle(m, rng, c - UP * (HALF_HEIGHT + .1), 4.2, 5, sides=6)


def build(ctx, sections) -> None:
    """Mark the bends of each (from, to) stretch of the main road."""
    road = ctx.world.main
    s = road.spline
    # Its own seed, so the boards leave the rest of the generated scenery as it is.
    rng = np.random.default_rng(4127)
    m, boards = None, 0
    for start, end in sections:
        for a, b, way in _bends(road, start, end):
            for d in np.linspace(a, b, max(2, round((b - a) / SPACING) + 1)):
                side = HALL_SIDE if road.zone(d).item() == "hall" else float(road.barrier_at(d)) + OUTSIDE
                q = s.point(d) - s.right(d) * (way * side)
                look = (q - s.point(d - READ_FROM)) * (1, 0, 1)
                look /= np.linalg.norm(look)
                if boards % BOARDS_PER_MESH == 0:
                    m = mesh(f"Waymark{boards // BOARDS_PER_MESH}", "Basalt", "Brass", "Lamp")
                    ctx.details.append(m)
                _board(m, rng, q + UP * HEIGHT, look, way)
                boards += 1
    print(f"TV waymarks {boards}")
