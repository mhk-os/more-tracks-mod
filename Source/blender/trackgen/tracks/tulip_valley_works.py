# myoo-ignore: comments-in-file-header
"""The millpond lock, flower market and cheese exchange on the north balcony."""
import numpy as np

from ..meshdata import MeshData
from ..spline import Spline

X, UP, Z = np.eye(3)
INK, TEAL, CREAM, RED, OCHRE, NAVY, JADE, GOLD = range(8)
TRACTOR, CHEESE, TULIP, TITLE = range(4)


def _panel_uv(x: int, y: int, width: int, height: int) -> tuple:
    """Four corners of a panel in the enamel atlas, inset to leave room for the mipmaps."""
    u0, u1 = (x + 4) / 1024, (x + width - 4) / 1024
    v0, v1 = 1 - (y + height - 4) / 512, 1 - (y + 4) / 512
    return (u0, v0), (u0, v1), (u1, v1), (u1, v0)


PAINT = tuple((_panel_uv(768 + i % 4 * 64, 256 + i // 4 * 128, 64, 128),) * 6 for i in range(8))
SIGNS = tuple(_panel_uv(i * 256, 256, 256, 256) for i in range(3)) + (_panel_uv(0, 0, 1024, 256),)


def _paint(mesh: MeshData, colour: int, centre, x, y, z, *, lamp: bool = False) -> None:
    mesh.box(mesh.slot('TV_LockLamp' if lamp else 'TV_Enamel'), centre, x, y, z, PAINT[colour])


def _sign(mesh: MeshData, tile: int, centre, right, forward, half: float) -> None:
    """A back-to-back sign with a rim, readable from either direction."""
    horiz = right * half
    vert = UP * (half * 0.25 if tile == TITLE else half)
    _paint(mesh, INK, centre, horiz, vert, forward * 0.18)
    for side in (-1, 1):
        c = centre - forward * (0.20 * side)
        r = horiz * side
        mesh.flat_quad(mesh.slot('TV_Enamel'), (c - r - vert, c - r + vert, c + r + vert, c + r - vert), SIGNS[tile])


def _brace(mesh: MeshData, colour: int, a, b, normal, radius: float) -> None:
    axis = (b - a) * 0.5
    width = np.cross(axis, normal) * (radius / np.linalg.norm(axis))
    _paint(mesh, colour, (a + b) * 0.5, width, axis, normal * radius)


def _portal(ctx, mesh: MeshData, d: float) -> None:
    """A painted lock frame with sloping stays and lit navigation lanterns."""
    road, bottom = ctx.world.main, 9.5
    s = road.spline
    c, r, t = s.point(d), s.right(d), s.tangent(d)
    width = float(road.barrier_at(d)) + 1.3
    for side in (-1, 1):
        q = c + r * (width * side)
        _paint(mesh, TEAL, q + UP * ((14 - bottom) / 2), r * .78, UP * ((14 + bottom) / 2), t * .85)
        for h in (1, 7.8, 13.5):
            _paint(mesh, CREAM, q + UP * h, r * .98, UP * .3, t * 1.05)
        _paint(mesh, GOLD, q + UP * 14.8, r * .64, UP * .9, t * .64, lamp=True)
        # Carry the pool just clear of the lintel onto the deck.
        light = q + UP * 14.8 + t * side * 2.4 - r * side
        ctx.layout['bakedLights'].append({'pos': light.tolist(), 'color': [1, .66, .22], 'intensity': 11, 'range': 16})
        _paint(mesh, INK, q + UP * 15.8, r * .87, UP * .18, t * .87)
        _brace(mesh, RED, q + UP * 7.8, q + UP * 12 - r * side * 4.5, t, .45)
        for depth in (-1, 1):
            foot = q + t * (depth * 5.2)
            _brace(mesh, TEAL, foot, q + UP * 7.7, r, .33)
            _paint(mesh, INK, foot - UP * (bottom / 2), r * .52, UP * (bottom / 2 + .3), t * .52)
    _paint(mesh, NAVY, c + UP * 12.35, r * (width + 1.55), UP * .68, t * .62)
    _paint(mesh, CREAM, c + UP * 13.18, r * (width + 1.6), UP * .17, t * .85)
    for depth in (-1, 1):
        _sign(mesh, TITLE, c + UP * 11.6 + t * depth * .95, r, t, min(width - 1.4, 10.5))


def _wheel(name: str, paddle: int, spoke: int) -> MeshData:
    """Paddles join a pair of open spoked rims. The axle runs along local X."""
    mesh = MeshData(name, [])
    for k in range(12):
        a = k * np.pi / 6
        radial = UP * np.cos(a) + Z * np.sin(a)
        chord = Z * np.cos(a) - UP * np.sin(a)
        _paint(mesh, paddle if k % 2 else RED, radial * 8.1, X * 2.45, radial * 1.18, chord * .22)
        next_radial = UP * np.cos(a + np.pi / 6) + Z * np.sin(a + np.pi / 6)
        for side in (-1, 1):
            o = X * side * 2.23
            _brace(mesh, OCHRE, o + radial * 7.7, o + next_radial * 7.7, X, .45)
            if k % 2 == 0:
                _paint(mesh, spoke, o + radial * 3.8, X * .34, radial * 3.85, chord * .42)
                _paint(mesh, INK, o + radial * 7.5, X * .58, radial * .38, chord * .38)
    _paint(mesh, RED, np.zeros(3), X * 2.94, UP * 1.45, Z * 1.45)
    return mesh


def _mill_run(ctx) -> None:
    road = ctx.world.main
    s = road.spline
    mesh = MeshData('LockGates', [])
    start, end, _ = next(zone for zone in road.zones if zone[2] == 'mill')
    _portal(ctx, mesh, start + 63)
    _portal(ctx, mesh, end - 65)
    wheels = [_wheel('PaddleWheel', TEAL, CREAM), _wheel('SunWheel', NAVY, GOLD)]
    ctx.models['tv_movers'] = wheels
    for k, (point, side) in enumerate((((14, -377), -1), ((84, -384), 1), ((160, -350), -1))):
        d = s.nearest(np.array(point))[0][0]
        r, t = s.right(d), s.tangent(d)
        hub = s.point(d) + r * side * (float(road.barrier_at(d)) + 5.4)
        hub[1] = 5.95
        for offset in (-3.75, 3.75):
            pier = hub + r * offset
            _paint(mesh, NAVY, pier - UP * 5, r * .55, UP * 6, t * .92)
            _paint(mesh, GOLD, pier + UP * 1, r * .72, UP * .26, t * 1.1)
        _paint(mesh, INK, hub, r * 4.8, UP * .52, t * .52)
        # Yaw the bearing along the deck's right vector, then turn the paddles about local X.
        yaw = np.arctan2(t[0], t[2]) / 2
        sy, cy = np.sin(yaw), np.cos(yaw)
        keys = []
        for f in np.linspace(0, 1, 25):
            a = (f + k / 12) * np.pi
            sa, ca = np.sin(a), np.cos(a)
            keys.append([f * 8, *hub, cy * sa, sy * ca, -sy * sa, cy * ca])
        ctx.layout['movers'].append({'name': f'MillWheel{k}', 'model': 'tv_movers', 'object': wheels[k % 2].name,
                                     'period': 8, 'keys': keys, 'sound': 'tv_paddles.ogg',
                                     'soundRange': [7, 37], 'soundVolume': .53})
    ctx.details.append(mesh)


def _drawbridge(ctx) -> None:
    """Twin counterweighted beams stand above the raised leaves, outside the jump corridor."""
    jump = ctx.world.jumps[0]
    s = jump.road.spline
    mesh = MeshData('DrawbridgeHoists', [])
    for d, direction in ((jump.a, 1), (jump.b, -1)):
        pivot = d - direction * 13
        c, r, t = s.point(pivot), s.right(pivot), s.tangent(pivot) * direction
        for side in (-1, 1):
            q = c + r * side * (float(jump.road.barrier_at(pivot)) + 1.4)
            tip = s.point(d) + s.right(d) * side * (float(jump.road.barrier_at(d)) + 1.4)
            _paint(mesh, CREAM, q + UP * 4.7, r * .8, UP * 9.5, t * .8)
            _paint(mesh, RED, q + UP * 3, r * .87, UP * 2.3, t * .87)
            _paint(mesh, GOLD, q + UP * 14.5, r * .74, UP * .64, t * .74, lamp=True)
            light = q + UP * 14.5 - r * side * 2.7 + t * 1.6
            ctx.layout['bakedLights'].append({'pos': light.tolist(), 'color': [1, .66, .22], 'intensity': 10, 'range': 16})
            _paint(mesh, NAVY, q + UP * 12.6 + t * 1.3, r * .95, UP * .84, t * 12.6)
            _paint(mesh, RED, q + UP * 11.5 - t * 9, r * 1.1, UP * 1.5, t * 1.8)
            _brace(mesh, INK, tip, q + UP * 12.6 + t * 13, r, .18)
            _brace(mesh, TEAL, q + UP * 5, q + UP * 12.6 - t * 6.5, r, .47)
            ctx.props.occupied.append((q[0], q[2], 4))
        _paint(mesh, TEAL, c + UP * 13.5, r * (float(jump.road.barrier_at(pivot)) + 2.3), UP * .5, t * .45)
    ctx.details.append(mesh)


def _flags(mesh: MeshData, c, r, t, width: float, h: float) -> None:
    """A sagging line of pennants over the stalls, above the chase camera."""
    for side in (-1, 1):
        q = c + r * side * width
        _paint(mesh, TEAL, q + UP * (h / 2 - .5), r * .19, UP * (h / 2 + 1), t * .19)
        _paint(mesh, GOLD, q + UP * (h + .6), r * .33, UP * .4, t * .33)
    colours = (RED, CREAM, NAVY, GOLD, TEAL)
    for i in range(14):
        a = (i - 7) / 7
        b = a + 1 / 7
        left, right = [c + r * width * x + UP * (h - 1.45 * (1 - x * x)) for x in (a, b)]
        _brace(mesh, INK, left, right, t, .075)
        tip = (left + right) * .5 - UP * 1.85 + t * .28
        uv = PAINT[colours[i % len(colours)]][0]
        for sign in (-1, 1):
            corners = (left, right, tip) if sign > 0 else (right, left, tip)
            mesh.tri(mesh.slot('TV_Enamel'), *(mesh.vertex(p, -t * sign, q) for p, q in zip(corners, uv)))


def _markets(ctx) -> None:
    road, props = ctx.world.main, ctx.props
    s = road.spline
    flowers = MeshData('BulbMarket', [])
    for point in ((274, 33), (213, 25), (-107, 28)):
        d = s.nearest(np.array(point))[0][0]
        c, r, t = s.point(d), s.right(d), s.tangent(d)
        width = float(road.barrier_at(d)) + 1.5
        _flags(flowers, c, r, t, width, 11.5)
        for side in (-1, 1):
            q = c + r * side * width
            props.occupied.append((q[0], q[2], 1.7))
            _sign(flowers, TULIP, q + UP * 5.5, r, t, 1.8)
    ctx.details.append(flowers)

    dairy = MeshData('CheeseExchange', [])
    a, b, _ = next(zone for zone in road.zones if zone[2] == 'market')
    centre = s.point((a + b) / 2)
    for side in (-1, 1):
        # On both approaches place the tractor warning before the open cobbles. Keep its posts out of the turn.
        d = a - 13 if side > 0 else b + 13
        c, r, t = s.point(d), s.right(d), s.tangent(d)
        width = float(road.barrier_at(d)) + 1.5
        for hand in (-1, 1):
            q = c + r * width * hand
            _paint(dairy, TEAL, q + UP * 1.5, r * .36, UP * 2.5, t * .16)
            _sign(dairy, TRACTOR, q + UP * 6.7, r, t, 2.85)
            props.occupied.append((q[0], q[2], 3.0))
        _flags(dairy, centre + X * side * 42, Z, -X, 26.8, 12.5)
        # Mark the loading bays on the two wings. Keep a continuous stripe of clear cobbles down the middle.
        for edge in (-1, 1):
            for i in range(2, 9):
                q = centre + X * side * (17 + edge * 14) + Z * side * (i * 2.8) + UP * .04
                _paint(dairy, CREAM, q, X * .46, UP * .015, Z * .96)
        for x in (-19, 0, 19):
            q = centre + Z * side * 30 + X * x
            for dx in (-6, 6):
                _paint(dairy, TEAL, q + X * dx + UP * 2.6, X * .36, UP * 3.8, Z * .36)
            for k in range(7):
                _paint(dairy, RED if k % 2 else CREAM, q + X * (k - 3) * 2.4 + UP * 6, X * 1.2,
                       UP * .26, Z * 3.6 + UP * side * 1.1)
            _sign(dairy, CHEESE, q + UP * 6.6 - Z * side * 3.95, X, Z, 2.3)
            for dx in (-3, 0, 3):
                pos = q + X * dx
                props.place('cheese', 'Exchange', pos[0], pos[2], 180 if side > 0 else 0, .88, .2)
        for x in range(-49, 50, 6):
            props.occupied.append((x, centre[2] + side * 30, 5.5))
    ctx.details.append(dairy)
    _deliveries(ctx, centre)


def _deliveries(ctx, centre: np.ndarray) -> None:
    """One tractor serves each bank of stalls. They turn across opposite lanes instead of boxing in the field."""
    path = [(27, 13), (25, 9), (20, 8), (9, 9), (6, 15), (10, 21), (21, 21), (26, 18)]
    period = 7.0
    for k, side in enumerate((-1, 1)):
        loop = Spline([centre + (X * x + Z * z) * side for x, z in path], True)
        keys = []
        for f in np.linspace(0, 1, 49):
            d = loop.length * (f + .38 * k)
            pos = loop.point(d)
            tangent = loop.tangent(d)
            yaw = np.arctan2(tangent[0], tangent[2]) / 2
            keys.append([f * period, *pos, 0, np.sin(yaw), 0, np.cos(yaw)])
        # The tractor model faces +X. Its box follows the animation root, along local +Z.
        ctx.layout['movers'].append({'name': f'Delivery{k}', 'prefab': 'tractor', 'scale': 1.65, 'yaw': -90,
                                     'period': period, 'keys': keys, 'hazard': 'Touch', 'aiAvoids': True,
                                     'collider': [3.3, 3.7, 4.65], 'sound': 'tv_tractor.ogg',
                                     'soundVolume': .65, 'soundRange': [6, 45]})


def _barn_lights(ctx) -> None:
    """Brass lanterns under the ridge, with a timber tie bearing each hook."""
    barn = next(cover for cover in ctx.world.track.covers if cover.style == 'barn')
    road = ctx.world.road(barn.road)
    s = road.spline
    a, b = s.nearest(np.array([barn.start, barn.end]))[0]
    mesh = MeshData('Hayloft', [])
    for d in (a + 9, b - 9):
        r, t = s.right(d), s.tangent(d)
        q = s.point(d) + UP * barn.height * ctx.world.track.size
        _paint(mesh, OCHRE, q, r * (float(road.barrier_at(d)) + .7), UP * .34, t * .32)
        _paint(mesh, INK, q - UP * .6, r * .12, UP * .36, t * .12)
        _paint(mesh, GOLD, q - UP * 1.5, r * .51, UP * .68, t * .51, lamp=True)
        for y in (.82, 2.18):
            _paint(mesh, INK, q - UP * y, r * .65, UP * .11, t * .65)
        ctx.layout['bakedLights'].append({'pos': (q - UP * 2.65).tolist(), 'color': [1, .53, .18],
                                          'range': 10, 'intensity': 5})
    ctx.details.append(mesh)


def build(ctx) -> None:
    """Place the operating mill and both markets before the surrounding props."""
    ctx.layout['movers'] = []
    ctx.layout['bakedLights'] = []
    ctx.layout['lighting'] = {
        'minimum': .13, 'sunShadowStrength': .76, 'indirectIntensity': .89,
        'emitters': [{'label': 'Lock lanterns', 'objectPattern': 'LockGates*|DrawbridgeHoists*',
                      'materialPattern': 'TV_LockLamp*', 'glowColor': [1, .67, .23], 'glowBake': 3,
                      'lights': 'None'}]}
    _barn_lights(ctx)
    _mill_run(ctx)
    _drawbridge(ctx)
    _markets(ctx)
