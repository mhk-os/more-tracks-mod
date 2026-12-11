# myoo-ignore: comments-in-file-header
"""The North Pole's fixed places shared by the track and its props: the toy factory's walls, the heights of the land
and the frozen sea, and the sea's shore line."""
import numpy as np

from ..track import smooth

GROUND = 2.0     # height of the village, the stables and the factory floor
SEA_ICE = 0.5    # height of the frozen sea
JUMP_TOP = 6.5   # height of the runway's end over the crevasse
HALL = (70.0, -300.0, 380.0, -160.0)  # the toy factory's walls as x0, z0, x1, z1
BELT_Z = -188.0  # centre line of the conveyor belt along the hall's north side


def shore(xz: np.ndarray) -> np.ndarray:
    """Distance north of the frozen sea's shore line (negative on the land). The land reaches further out where the
    road comes down to the ice in the east and goes ashore in the west."""
    x = xz[:, 0]
    line = 226.0 + 9.0 * np.sin(x / 47.0 + 0.8) + 5.0 * np.sin(x / 19.0 - 0.3)
    line += 36.0 * smooth((x - 380.0) / 90.0) + 34.0 * smooth((-230.0 - x) / 70.0)
    return xz[:, 1] - line


def in_hall(xz: np.ndarray, margin: float = 0.0) -> np.ndarray:
    """Whether points lie inside the toy factory's walls, grown by margin."""
    x0, z0, x1, z1 = HALL
    return (xz[:, 0] > x0 - margin) & (xz[:, 0] < x1 + margin) & (xz[:, 1] > z0 - margin) & (xz[:, 1] < z1 + margin)
