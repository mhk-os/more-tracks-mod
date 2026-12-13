# myoo-ignore: comments-in-file-header
"""Reset curtains along exposed edges of the Junction's playable ground."""
from ..meshdata import MeshData
from ..roads import CURTAIN_TOP


def curtain(bounds: MeshData, a, b, size: float) -> None:
    """Meet the shelf drop floor below the lip and reach the rail curtain height above it."""
    ax, ay, az = a
    bx, by, bz = b
    top = CURTAIN_TOP * size
    low_a = bounds.vertex((ax, ay - 16, az))
    high_a = bounds.vertex((ax, ay + top, az))
    low_b = bounds.vertex((bx, by - 16, bz))
    high_b = bounds.vertex((bx, by + top, bz))
    bounds.quad(0, low_a, high_a, high_b, low_b)
    bounds.quad(0, low_b, high_b, high_a, low_a)
