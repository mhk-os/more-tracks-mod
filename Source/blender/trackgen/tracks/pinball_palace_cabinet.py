# myoo-ignore: comments-in-file-header
"""The cabinet, switch banks and electromechanical parts in design metres."""
import numpy as np

from ..meshdata import MeshData

X, Y, Z = np.eye(3)
UV = ((0, 0), (0, 1), (1, 1), (1, 0))
INK, RED, BLUE = (.06, .026, .15), (1, .05, .17), (.08, .17, .53)
GOLD, AQUA, PINK, PEARL = (1, .6, .07), (.05, .95, 1), (1, .105, .52), (1, .98, .83)
CHROME = (.56, .75, .93)
LACQUER, NEON, STRIPE = range(3)
BALL_RADIUS = 4.2


def _mesh(name):
    return MeshData(name, ['PP_Enamel', 'PP_Neon', 'PP_Stripe'])


def _frame(ctx, metres):
    s = ctx.world.main.spline
    d = 2 * metres + ctx.world.finish
    return s.point(d), s.right(d), s.tangent(d)


def _box(mesh, c, r, h, f, colour, slot=LACQUER):
    start = len(mesh.col)
    mesh.box(slot, c, r, h, f, uv_scale=6)
    mesh.col[start:] = [(*colour, 1)] * (len(mesh.col) - start)


def _light(ctx, c, colour, radius=14, intensity=6):
    ctx.layout['bakedLights'].append(dict(pos=c.tolist(), color=colour, range=radius, intensity=intensity))


def _sound(ctx, c, name):
    ctx.layout['sounds'].append(dict(pos=c.tolist(), clip=f'pp_{name}.ogg', volume=.55, full=5, fade=42))


def _turn(mesh, c, profile, n=16, axis=Y, radial=X):
    """Lathe. Each row colours the segment arriving at that radius and height."""
    theta = np.linspace(0, 2*np.pi, n + 1)[:, None]
    ring = np.cos(theta) * radial + np.sin(theta) * np.cross(radial, axis)
    previous = None
    for h, radius, colour, slot in profile:
        row = c + axis*h + ring*radius
        if previous is not None:
            for i in range(n):
                mesh.flat_quad(slot, (previous[i], row[i], row[i+1], previous[i+1]), UV, colour)
        previous = row


def _wall(ctx, points, height=8):
    wall = ctx.walls[0]
    for a, b in zip(points, points[1:]):
        for p, q in ((a, b), (b, a)):
            wall.flat_quad(0, (p-Y*2, p+Y*height, q+Y*height, q-Y*2), UV)


def _circle(c, radius, count=20):
    a = np.linspace(0, 2*np.pi, count + 1)[:, None]
    return c + radius * (np.cos(a)*X + np.sin(a)*Z)


def _bumper(ctx, mesh, c, radius, colour, solid=False):
    """A mushroom rubber ring below a bevelled, internally lit jewel cap."""
    profile = ((-.3, .92, INK, 0), (.04, 1, BLUE, 0), (.14, .96, GOLD, 0), (.16, .65, PEARL, 0),
               (.72, .57, RED, 0), (.75, .93, INK, 0), (.89, 1, colour, 1), (.98, 1, PEARL, 1),
               (1.14, 1, colour, 1), (1.18, .9, GOLD, 0), (1.26, .88, RED, 0), (1.28, .76, GOLD, 0),
               (1.5, .61, colour, 1), (1.65, .34, colour, 0), (1.7, .01, PEARL, 1))
    _turn(mesh, c, [(h*radius, r*radius, ink, slot) for h, r, ink, slot in profile], 14)
    if solid:
        ctx.layout.setdefault('bumpers', []).append(dict(centre=c.tolist(), radius=radius,
                                                        height=profile[-1][0]*radius, knockback=16))
        _light(ctx, c + Y*radius, colour, 10, 4)


def _backglass(ctx, mesh, d, label, size):
    c, r, f = _frame(ctx, d)
    p = c + Y*(15 + size/4)
    for side in (-1, 1):
        leg = c + side*r*(size-.85)
        _box(mesh, leg + Y*(size/8-5), r*1.6, Y*(size/8+20), f*2.3, BLUE)
        _box(mesh, leg + Y*6 - f*2.5, r*.86, Y*9, f*.23, GOLD, NEON)
        _light(ctx, leg + Y*7 - side*r*2, GOLD)
    _box(mesh, p, r*(size+2), Y*(size/4+2), f*2, INK)
    _box(mesh, p, r*(size+1), Y*(size/4+1), f*2.1, GOLD)
    q = p - 2.14*f
    u, v = size*r, size*Y/4
    mesh.flat_quad(mesh.slot('PP_'+label), (q-u-v, q-u+v, q+u+v, q+u-v), UV)
    for i in range(-4, 5):
        foot = p + v + r*i*size/5 + Y*2
        height = 6 - abs(i)
        _box(mesh, foot + Y*height*.5, r*1.5, Y*height*.5, f*1.2, RED)
        _box(mesh, foot + Y*height, r*1.6, Y*1.2, f*1.4, AQUA if i%2 else PEARL, NEON)


def _lane(ctx, mesh, d, side):
    """A three-arrow rollover inset, following the height and tangent at each end."""
    c, r, f = _frame(ctx, d)
    yaw = np.degrees(np.arctan2(f[0], f[2]))
    ctx.layout['zones'].append(dict(kind='Boost', centre=(c+r*side+Y).tolist(), yaw=yaw, size=[7.2, 4, 12]))

    def point(across, forward, lift):
        centre, right, _ = _frame(ctx, d + forward/2)
        return centre + right*(side+across) + Y*lift

    for start in range(-7, 7):
        mesh.flat_quad(0, tuple(point(u, start+v, .095) for u, v in ((-4,0), (-4,1), (4,1), (4,0))), UV, INK)
    for offset in (-4, 0, 4):
        for sign in (-1, 1):
            arrow = [point(sign*u, offset+v, .15) for u, v in ((0,0), (0,2.4), (3.4,.4), (3.4,-2))]
            mesh.flat_quad(1, arrow[::sign], UV, AQUA if offset == 0 else GOLD)
    _light(ctx, c+r*side+Y*2, AQUA, 7, 2.4)


def _open_tables(ctx, mesh):
    """Two flared playfields. Keep the physical rail on the lip, inside the terrain resets."""
    s = ctx.world.main.spline
    bounds = ctx.collision.setdefault('Bounds', MeshData('TableBounds', ['COL']))
    for a, b, label in ctx.world.main.zones:
        if label not in ('fan', 'jackpot'):
            continue
        ds = np.linspace(a, b, 112)
        width = np.minimum(1, np.minimum(ds-a, b-ds)/85)
        width = ctx.world.main.barrier_at(ds)*(1-width) + width*(51 + 4*np.sin(ds/45))
        for sign in (-1, 1):
            path = s.point(ds) + s.right(ds)*sign*width[:, None]
            mesh.wall_run(STRIPE, path, 1.65, -.55, 2.2, 6)
            _wall(ctx, path, 2)
            for p, q in zip(path, path[1:]):
                for x, z in ((p, q), (q, p)):
                    bounds.flat_quad(0, (x+Y*2, x+Y*22, z+Y*22, z+Y*2), UV)
            for p in path[3:-3:5]:
                _box(mesh, p+Y*2, X*.87, Y*.45, Z*.87, PINK if sign > 0 else AQUA, NEON)
    for i, (d, offset) in enumerate(((101, 19), (120, -28), (135, 32), (153, -17), (171, 16), (189, -32),
                                     (207, 27), (224, -18), (1205, -20), (1230, 30), (1298, -31), (1350, 22))):
        c, r, _ = _frame(ctx, d)
        _bumper(ctx, mesh, c+r*offset, 6.4 if i%3 else 7.5, (PINK, AQUA, GOLD)[i%3], True)
    for d in (128, 1320):
        _sound(ctx, _frame(ctx, d)[0], 'chimes')


def _plungers(ctx, mesh):
    for sign in (-1, 1):
        c, r, f = _frame(ctx, 22)
        foot = c + r*sign*23
        _box(mesh, foot - Y*2, r*7, Y*2, f*41, BLUE)
        pivot = foot + Y*6
        for k in (-1, 1):
            _box(mesh, foot + Y*4 + f*k*34, r*6, Y*5, f*1.8, RED)
        _turn(mesh, pivot, [(-40, 2.3, CHROME, 0), (38, 2.3, CHROME, 0), (38, 6.8, INK, 0),
                            (41, 7.4, RED, 0), (43, 7.2, PINK, 1), (44, .01, RED, 0)], 18, f, r)
        t = np.linspace(0, 1, 175)[:, None]
        helix = pivot + (t-.5)*66*f + 4.65*(np.cos(24*np.pi*t)*r + np.sin(24*np.pi*t)*Y)
        for p, q in zip(helix, helix[1:]):
            axis = (q-p)/2
            normal = np.cross(axis, f)
            normal *= .72 / np.linalg.norm(normal)
            _box(mesh, (p+q)/2, normal, axis*1.19, f*.72, CHROME)
    _sound(ctx, pivot, 'spring')


def _ball_model():
    """Paint the reflected horizon, a cabinet light and dark floor into a silver sphere."""
    ball = _mesh('SilverBall')
    angles = np.linspace(0, 2*np.pi, 33)
    for i, v in enumerate(np.linspace(-np.pi/2, np.pi/2, 21)):
        row = []
        for j, a in enumerate(angles):
            n = np.array([np.cos(v)*np.cos(a), np.sin(v), np.cos(v)*np.sin(a)])
            sky = np.interp(n[1], [-1, -.5, -.18, -.03, .06, .24, .65, 1], [.12,.66,.42,.09,.16,.95,.52,.9])
            shine = max(0, n @ np.array([-.52,.67,-.53])) ** 38
            colour = np.minimum(1, sky*np.array([.79,.93,1.08]) + shine*1.9)
            row.append(ball.vertex(n*BALL_RADIUS, n, (j/32, i/20), col=colour))
            if i and j:
                ball.quad(0, prev[j-1], row[j-1], row[j], prev[j])
        prev = row
    return ball


def _balls(ctx, mesh):
    for i, (d, sign) in enumerate(((332, -1), (454, 1))):
        c, r, f = _frame(ctx, d)
        # The equator clears the low rail. Start the box at 45 degrees mid-stroke
        # so its lower outside corner reaches a kart beside either rail.
        rail = ctx.world.main.barrier_at(ctx.world.finish + 2*d)
        travel = rail - BALL_RADIUS + .35
        axle = c + Y*(BALL_RADIUS-.03)
        yaw = np.arctan2(f[0], f[2])/2
        sy, cy = np.sin(yaw), np.cos(yaw)
        keys = []
        period = 5.6
        for k in range(64):
            x = sign*travel*np.cos(k*np.pi/32)
            half = np.pi/8 - x/(2*BALL_RADIUS)
            sr, cr = np.sin(half), np.cos(half)
            keys.append([k*period/64, *(axle + r*x), sy*sr, sy*cr, cy*sr, cy*cr])
        ctx.layout['movers'].append(dict(name=f'Ball{i}', model='pp_movers', object='SilverBall', keys=keys,
                                         period=period, hazard='Touch', aiAvoids=True, collider=[7, 7, 7],
                                         sound='pp_roll.ogg', soundRange=[6, 48]))
        for k in (-1, 1):
            # Leave the ring of the stop beyond the ball's equator at full travel.
            foot = c+r*k*(rail+5.6)
            _bumper(ctx, mesh, foot, 5, RED)
            _box(mesh, foot+Y*10, r*.8, Y*4, f*.8, INK)
            for j in range(3):
                _box(mesh, foot + Y*(10+j*2), r*2.6, Y*.58, f*2.6, GOLD, NEON)
            _light(ctx, foot+Y*8, RED)
        for j in (-1, 1):
            _box(mesh, c + f*j*5.2 + Y*.08, r*(rail-1), Y*.04, f*.27, GOLD, NEON)


def _flippers(ctx, mesh):
    ctx.layout.setdefault('effects', {})['hit.flipper'] = dict(name='Flipper', duration=.2, spinTurns=1,
                                                               lockControls=True, hostile=True, damage=0)
    paddle = _mesh('Flipper')
    _box(paddle, X*8, X*8, Y*1.75, Z*2.2, RED)
    _box(paddle, X*8+Y*1.74, X*8, Y*.25, Z*1.8, PEARL, NEON)
    for x, radius in ((0, 2.65), (16, 2.15)):
        _turn(paddle, X*x, [(-1.78, radius, RED, 0), (1.76, radius, RED, 0), (2, radius*.86, PEARL, 1),
                             (2.12, radius*.59, GOLD, 0), (2.18, .01, BLUE, 0)])
    for x in (4, 7, 10, 13):
        _box(paddle, X*x+Y*2, X*.82, Y*.09, Z*1.3, PINK)
    ctx.models['pp_movers'].append(paddle)
    for i, (d, side, at) in enumerate(((1248, -1, .3), (1270, 1, 1.65), (1325, -1, .96), (1325, 1, 2.25))):
        c, r, f = _frame(ctx, d)
        pivot = c + side*r*22
        _turn(mesh, pivot, [(-1, 3.2, INK, 0), (.31, 3.2, GOLD, 0), (.5, 1.33, GOLD, 0),
                             (4.8, 1.33, CHROME, 0), (4.8, .01, AQUA, 1)])
        _light(ctx, pivot+Y*6, PINK, 13, 5)
        keys = []
        stroke = ((0, -62), (.24, -45), (.42, -20), (.55, 0), (.72, 22), (.86, 34),
                  (1.3, 34), (1.6, 13), (1.85, -12), (2.1, -37), (2.4, -62))
        initial = np.interp(3.6-at, *zip(*stroke))
        for dt, angle in ((-at, initial), *stroke):
            a = np.radians(angle)
            direction = -side*r*np.cos(a) + f*np.sin(a)
            half = np.arctan2(-direction[2], direction[0])/2
            keys.append([(at+dt)%3.6, *(pivot+Y*2.38), 0, np.sin(half), 0, np.cos(half)])
        ctx.layout['movers'].append(dict(name=f'Flipper{i}', model='pp_movers', object='Flipper', keys=sorted(keys),
                                         period=3.6, hazard='Solid', aiAvoids=True, knockback=12, effect='hit.flipper',
                                         collider=[20.5, 3.55, 4.4],
                                         sound='pp_coil.ogg', soundAt=at, soundRange=[4, 41]))


def _jackpot(ctx, mesh):
    c, r, _ = _frame(ctx, 1285)
    pit = c+r*31
    # A raised roll of gold hides the bottom of the concentric light well from the driver.
    profile = [(-.6, 11, BLUE, 0), (1, 11, BLUE, 0), (1.6, 10, GOLD, 1), (1.7, 9.3, PEARL, 1),
               (1.25, 8.8, RED, 0), (.9, 8.3, PINK, 1), (.8, 7.5, INK, 0), (.6, 6, AQUA, 1),
               (.49, 5.2, INK, 0), (.32, 4.7, PINK, 1), (.25, .01, INK, 0)]
    _turn(mesh, pit, profile, 32)
    _wall(ctx, _circle(pit, 11, 32), 1.8)
    _light(ctx, pit+Y*4, PINK, 18, 11)
    ctx.layout['fx'].append(dict(pos=(pit+Y*2).tolist(), prefab='VFX_Sparkle', scale=3))
    for i, p in enumerate(_circle(pit, 10, 16)[:-1]):
        _box(mesh, p+Y*2.35, X*.7, Y*.72, Z*.7, PEARL if i%2 else GOLD, NEON)


def _return(ctx, mesh):
    """A curved striped hood, with separate inner and outer skins and chased lamps."""
    prev = None
    for i, d in enumerate(np.linspace(640, 781, 73)):
        c, r, f = _frame(ctx, d)
        shape = [(-18,-1), (-18,9), (-11,17), (11,17), (18,9), (18,-1),
                 (16,-1), (16,8), (10,15), (-10,15), (-16,8), (-16,-1), (-18,-1)]
        row = [c+r*x+Y*y for x, y in shape]
        if prev is not None:
            for j in range(12):
                colour = (PINK if i%8 == 1 else BLUE) if j not in (2,8) else INK
                mesh.flat_quad(NEON if i%8 == 1 else LACQUER, (prev[j], row[j], row[j+1], prev[j+1]), UV, colour)
        if i in (0, 72):
            for j in range(5):
                mesh.flat_quad(STRIPE, (row[j], row[j+1], row[10-j], row[11-j])[::1 if i == 0 else -1], UV)
        if i%6 == 0:
            for sign in (-1, 1):
                _box(mesh, c + r*sign*6 + Y*14.75, r*3.6, Y*.51, f*1.1, AQUA if i%12 else GOLD, NEON)
            _light(ctx, c + Y*12, AQUA if i%12 else GOLD, 16, 9)
        prev = row


def _broken_rails(ctx, mesh):
    """Terminate the elevated rails at the take-off in twin rows of amber lamps."""
    jump = ctx.world.jumps[0]
    s = jump.road.spline
    for side in (-1, 1):
        for end, direction in ((jump.a, -1), (jump.b, 1)):
            for i in range(5):
                d = end + direction*(1 + i*5)
                r, f = s.right(d), s.tangent(d)
                p = s.point(d) + r*side*16.5
                top = 7-i if direction < 0 else 3.5
                _box(mesh, p - Y*7, r*.94, Y*(7+top), f*.92, BLUE)
                _box(mesh, p + Y*top, r*1.35, Y*1.2, f*1.4, GOLD if direction < 0 else AQUA, NEON)
                if i == 0:
                    _light(ctx, p+Y*top, GOLD if direction < 0 else AQUA, 13, 8)
            p = s.point(end) + r*side*16.5
            _box(mesh, p-Y*3, r*1.2, Y*2, f*1, RED)
    for i in (0, 1, 2):
        p = s.point(jump.centre)
        p[1] = 25 + i*5
        _box(mesh, p, X*6.7, Y*.45, Z*32, PINK if i%2 else AQUA, NEON)


def _wireforms(ctx):
    """High return tracks on forked supports carry spare balls across the empty infield."""
    for k, (start, end) in enumerate((((103, -85), (31, 263)), ((-169, -55), (-209, 250)),
                                       ((-123, 191), (64, 162)), ((-72, 81), (133, 87)))):
        mesh = _mesh(f'Wireform{k}')
        a, b = (np.array((2*x, 0., 2*z)) for x, z in (start, end))
        f = (b-a)/np.linalg.norm(b-a)
        r = np.cross(Y, f)
        t = np.linspace(0, 1, 49)[:, None]
        path = a + t*(b-a) + np.sin(t*2*np.pi)*r*38 + (22 + t*40)*Y
        for sign in (-1, 1):
            mesh.wall_run(STRIPE, path + r*sign*6, 2, -2, 4, 12)
            mesh.wall_run(NEON, path + r*sign*6, 1.8, 2, .8, 5)
        for i, p in enumerate(path[::6]):
            _box(mesh, p-Y*3, r*8, Y*1.25, f*2, GOLD)
            _box(mesh, p-Y*(p[1]/2+2), r*2.7, Y*(p[1]/2+1), f*2.2, BLUE)
            if i%3 == 0:
                _bumper(ctx, mesh, p-Y*p[1], 12, (AQUA, PINK, GOLD)[(i+k)%3])
        for p in path[k+2::16]:
            _turn(mesh, p+Y*8.6, [(np.sin(v)*8, max(.01, np.cos(v)*8), col, 0)
                                   for v, col in zip(np.linspace(-np.pi/2, np.pi/2, 9),
                                                     (BLUE, INK, CHROME, BLUE, INK, PEARL, CHROME, BLUE, PEARL))])
        ctx.details.append(mesh)


def _targets(mesh, c, r, f, colour, height):
    _box(mesh, c, r*3.6, Y*5, f*1.85, INK)
    _box(mesh, c+Y*height/2, r*3, Y*(height/2), f*1.5, colour)
    p = c+Y*(height-3.5)-f*1.64
    _box(mesh, p, r*2, Y*2, f*.18, PEARL, NEON)
    _box(mesh, p-f*.29, r*1.23+Y*1.23, r*1.23-Y*1.23, f*.12, BLUE)


def _insert_stars(ctx):
    """Flush five-point inserts, clustered around the open playfields and in the infield."""
    for x, z in ctx.rng.uniform((-700, -490), (570, 760), (510, 2)):
        clearance = ctx.world.clearance(np.array([[x, z]]))[0]
        if clearance < 13:
            continue
        mesh = ctx.foliage.mesh('Inserts', x, z)
        slot = mesh.slot('PP_Neon')
        colour = (AQUA, PINK, GOLD)[int(x) % 3]
        radius = min(clearance*.5, ctx.rng.uniform(3, 15))
        points = _circle(np.array([x, 0, z]), radius, 10)
        points[1::2] = .45*points[1::2] + .55*np.array([x, 0, z])
        points[:, 1] = ctx.terrain.surface(points[:, [0, 2]])
        if np.ptp(points[:, 1]) > .01:
            continue
        centre = mesh.vertex((x, points[0, 1]+.06, z), Y, col=colour)
        ring = [mesh.vertex(p+Y*.06, Y, col=colour) for p in points]
        for a, b in zip(ring, ring[1:]):
            mesh.tri(slot, centre, b, a)


def _cabinet_rim(ctx):
    mesh = _mesh('CabinetRim')
    path = np.array([[-749,0,-509], [-749,0,793], [599,0,793], [599,0,-509], [-749,0,-509]], float)
    # Keep the long sides below Unity's 500 m triangle limit while retaining the corner mitres.
    spans = np.linspace(path[:-1], path[1:], 4, endpoint=False, axis=1).reshape(-1, 3)
    mesh.wall_run(STRIPE, np.vstack((spans, path[0])), 12, -6, 25, 42)
    for p, q in zip(path, path[1:]):
        run = (q-p)/np.linalg.norm(q-p)
        for i, c in enumerate(np.linspace(p, q, 29, endpoint=False)):
            _box(mesh, c+Y*21, run*22.5, Y*2, np.cross(run, Y)*6, AQUA if i%2 else GOLD, NEON)
    ctx.details.append(mesh)


def cabinet(ctx) -> None:
    ctx.layout.update(bakedLights=[], zones=[], movers=[], sounds=[], fx=[])
    ctx.models['pp_movers'] = [_ball_model()]
    ctx.walls.append(MeshData('PlayfieldWalls', ['COL']))
    _cabinet_rim(ctx)
    _insert_stars(ctx)
    _wireforms(ctx)
    playfield = _mesh('Playfield')
    _plungers(ctx, playfield)
    _open_tables(ctx, playfield)
    _balls(ctx, playfield)
    _flippers(ctx, playfield)
    _jackpot(ctx, playfield)
    hood = _mesh('StripedReturn')
    _return(ctx, hood)
    _broken_rails(ctx, hood)
    ctx.details.append(hood)
    for d, label, width in ((52, 'Title', 29), (286, 'Score', 35), (590, 'Score', 46), (640, 'Extra', 24),
                            (1100, 'Bonus', 38), (1306, 'Bonus', 61), (1600, 'Score', 29), (1922, 'Title', 28)):
        _backglass(ctx, playfield, d, label, width)
    for d, side in ((36, -4.7), (186, 4.6), (590, -4.3), (754, 4.6), (918, 4.4), (1040, -4.3), (1375, 4.4),
                    (1574, 4.3), (1786, -4.7), (1900, 4.5)):
        _lane(ctx, playfield, d, side)
    ctx.details.append(playfield)
    # Across the inside of the exit curve, offset the bank to leave a gap behind it.
    for i, d in enumerate((1442, 1447, 1452, 1457, 1462, 1467, 1472, 1477)):
        c, r, f = _frame(ctx, d)
        _targets(playfield, c-r*20, r*.48+f*.88, f*.48-r*.88, (AQUA, RED, GOLD)[i%3], 12+i%4*2)
    for i, d in enumerate(range(276, 1996, 12)):
        if 625 < d < 790 or 1150 < d < 1397 or 1420 < d < 1500 or 1674 < d < 1729:
            continue
        if 816 < d < 859 or 312 < d < 350 or 438 < d < 470:
            continue
        c, r, f = _frame(ctx, d)
        if i%8 == 0:
            bank = _mesh(f'Switches{d}')
            ctx.details.append(bank)
        for side in (-1, 1):
            p = c + side*r*(24 if d < 500 else 21)
            p[1] = float(ctx.terrain.surface(p[[0,2]][None])[0])
            colour = (GOLD, AQUA, PINK)[(i+side)%3]
            if 1490 < d < 1680 and side < 0:
                continue
            if d > 1720 or 481 < d < 625 or 920 < d < 1100:
                _targets(bank, p, r*.8+side*f*.6, f*.8-side*r*.6, colour, 10+i%5*2)
            elif i%3 == 0:
                _bumper(ctx, bank, p+side*r*7-Y*3, 9, colour)
            else:
                _box(bank, p+Y*2, r*1.4, Y*4, f*1.4, BLUE)
                _box(bank, p+Y*6, r*1.6, Y*1.6, f*1.6, colour, NEON)
    cut = ctx.world.shortcuts[0].spline
    for i, d in enumerate(np.arange(82, cut.length-65, 16)):
        for sign in (-1, 1):
            p = cut.point(d)+cut.right(d)*sign*13
            _targets(playfield, p, cut.right(d)*.8, cut.tangent(d), GOLD if i%2 else AQUA, 9)
        if not i%3:
            _light(ctx, p+Y*5, GOLD)
