# myoo-ignore: comments-in-file-header
"""The ground plan of the Stadium track shared by its modules: the stadium's shape, the car park, the training ground,
the river and the harbour, the tram line, the landmarks and the heights of the ground and the decks (layout metres)."""
import numpy as np

# The running track round the pitch has straights along x at z = +-R0 between x = -A and A and half circles of radius
# R0 round (+-A, 0) at the ends. The stands, the concourse and the roof follow the same shape further out.
A, R0 = 70.0, 76.0
STAND_FRONT, STAND_BACK = 18.0, 58.0   # offsets of the stands' front wall and outer wall from the running track
CONCOURSE = 74.0                       # offset of the concourse road
DECK = 12.0                            # height of the car park's top deck and of the concourse
GROUND = 0.3                           # the city's ground
FLOOR = 0.5                            # the roads on the ground
CAR_PARK = (-372.0, 124.0, -124.0, 176.0)   # x0, z0, x1, z1 of the car park building under the top deck
# The training ground's pitches (centres), 2 east of the road down its west side and 1 west of it.
TRAINING = ((-336.0, -48.0), (-336.0, -156.0), (-522.0, -16.0))
TRAINING_SIZE = (66.0, 96.0)                # their size across (x) and along (z)
CLUB_GROUNDS = (-576.0, -250.0, -270.0, 40.0)   # the training ground's lawn, x0, z0, x1, z1
CLUBHOUSE = (-300.0, -302.0)                # in the bend of the road round the training ground
MUSEUM = (-468.0, -296.0)                   # the club museum south of the training ground
TROPHY_ISLAND = (-306.0, 38.0, 15.0)        # the giant trophy's round island by the road out of the stadium
TV_TOWER = (-586.0, -286.0)
RIVER = [(-690, 0, -580), (-668, 0, -470), (-646, 0, -388), (-640, 0, -300), (-652, 0, -228), (-664, 0, -186)]
RIVER_HALF = 18.0
HARBOUR = [(-720, 0, -150), (-600, 0, -150)]
TRAM_X = -762.0                             # the tram viaduct runs north-south along this line
TRAM_SOUTH, TRAM_NORTH = -560.0, -214.0     # its ends, the terminus at the north end
TRAM_DECK = 9.2                             # height of the tram's rails
WATER_LEVEL = -1.0


def oval(angle: float, off: float) -> tuple[float, float]:
    """Point of the stadium's shape offset from the running track's centre line, towards angle (degrees, 0 = +x)."""
    a = np.radians(angle)
    r = R0 + off
    cx = A if np.cos(a) >= 0 else -A
    return float(cx + r * np.cos(a)), float(r * np.sin(a))


def offset(xz: np.ndarray) -> np.ndarray:
    """Signed distance of points from the running track's centre line (positive outside it)."""
    xz = np.atleast_2d(xz)
    x, z = np.abs(xz[:, 0]), xz[:, 1]
    return np.where(x <= A, np.abs(z), np.hypot(x - A, z)) - R0


def in_box(xz: np.ndarray, box: tuple, grow: float = 0.0) -> np.ndarray:
    xz = np.atleast_2d(xz)
    x0, z0, x1, z1 = box
    return (xz[:, 0] > x0 - grow) & (xz[:, 0] < x1 + grow) & (xz[:, 1] > z0 - grow) & (xz[:, 1] < z1 + grow)


def in_training(xz: np.ndarray, grow: float = 0.0) -> np.ndarray:
    """Whether points lie on one of the training pitches, grown by grow metres."""
    xz = np.atleast_2d(xz)
    out = np.zeros(len(xz), bool)
    w, h = TRAINING_SIZE
    for cx, cz in TRAINING:
        out |= (np.abs(xz[:, 0] - cx) < w / 2 + grow) & (np.abs(xz[:, 1] - cz) < h / 2 + grow)
    return out


def in_club(xz: np.ndarray) -> np.ndarray:
    """Whether points lie on the training ground's lawn, round the pitches and in the road's bend by the clubhouse."""
    xz = np.atleast_2d(xz)
    bend = np.hypot(xz[:, 0] - CLUBHOUSE[0], xz[:, 1] - CLUBHOUSE[1]) < 46.0
    return in_box(xz, CLUB_GROUNDS) | bend | in_training(xz, 10.0)


def park(xz: np.ndarray) -> np.ndarray:
    """How far inside the park round the harbour points lie (positive inside)."""
    xz = np.atleast_2d(xz)
    ax, az = HARBOUR[0][0], HARBOUR[0][2]
    bx, bz = HARBOUR[1][0], HARBOUR[1][2]
    t = np.clip((xz[:, 0] - ax) / (bx - ax), 0.0, 1.0)
    d = np.hypot(xz[:, 0] - (ax + t * (bx - ax)), xz[:, 1] - (az + t * (bz - az)))
    wave = 6.0 * np.sin(xz[:, 0] / 23.0) + 5.0 * np.cos(xz[:, 1] / 19.0)
    return 80.0 + wave - d
