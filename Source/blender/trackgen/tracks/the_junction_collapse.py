# myoo-ignore: comments-in-file-header
"""The last lap. The station and its exposed links break up, leaving the other worlds intact."""
from math import cos, sin, tau

import numpy as np

from .the_junction_stone import O, UP, X, Z, arc, isle, mesh, polygon, turn
from .the_junction_worlds import frame, mover

EVENT = "Unravelling"
EMBER = (1, .34, .055)
WHITE_HOT = (1, .86, .48)
SEAM = (.41, .15, 1)
ICE = (.48, .96, 1)
# The front overtakes the field, leaving an open fissure even for a slow arrival.
WAVE_END = 306


def key(t, p, axis=UP, angle=0):
    return [t, *p, *(axis * sin(.5 * angle)), cos(.5 * angle)]


def animate(ctx, model, keys, period=WAVE_END, **options):
    mover(ctx, model, model, keys, period, event=EVENT, once=period == WAVE_END, **options)


def _shelf(ctx, rng, index, d, arrival):
    road = ctx.world.main
    c, r, f = frame(road, d)
    # Flat tangents reserved by the shelf generator. Overlap the last few cm beneath the deck lip.
    base = c + r * (road.barrier_at(d) + .6 * ctx.world.track.size - .12) - UP * .05
    cuts = np.linspace(-72, 72, 9)
    outer = [r * w + f * (a + rng.uniform(-5, 5)) for a, w in zip(cuts, (6, 21, 28, 22, 32, 18, 26, 19, 5))]
    sections = []
    for i, (a, b) in enumerate(zip(cuts, cuts[1:])):
        name = f"Fault{index}_{i}"
        slab = mesh(name, "Basalt", "Lamp")
        rim = [f * a, f * b, outer[i + 1], outer[i]]
        centre = np.mean(rim, axis=0)
        point = centre - UP * rng.uniform(12, 21)
        polygon(slab, 0, rim, UP, tile=13, col=(.72, .67, .81))
        for u, v in zip(rim, rim[1:] + rim[:1]):
            out = .5 * (u + v) - centre
            polygon(slab, 0, (u, v, point), out, col=(.38, .32, .54))
            vein = [edge * (1 - t) + point * t + out * .004 for edge, t in
                    ((u, .07), (v, .07), (v, .11), (u, .11))]
            polygon(slab, 1, vein, out, col=SEAM)
        ctx.models["jx_movers"].append(slab)
        release = arrival + (i - 3) * 1.6
        drift = r * rng.uniform(3, 10)
        keys = [key(0, base), key(release, base), key(release + .35, base + drift * .2 - UP * .8, f, -.11),
                key(release + 1.2, base + drift - UP * 13, f, -.74),
                key(release + 3.2, base + drift * 2 - UP * 112, f, -2.35)]
        animate(ctx, name, keys, platformUntil=release)
        sections.append(release)

    # The opening under each bank is a long, hollow lens. Its twin lips protrude through the
    # drivable edge in the warning phase. The middle stays empty down to the drop plane.
    scar = mesh(f"Breach{index}", "Lamp", "Basalt")
    for i in range(24):
        a, b = i * tau / 24, (i + 1) * tau / 24
        def lip(angle, scale, depth):
            return f * (66 * cos(angle) * scale) + r * (11 + (10 + 1.1 * sin(7 * angle)) * sin(angle) * scale) - UP * depth
        polygon(scar, 0, (lip(a, 1, 2), lip(b, 1, 2), lip(b, .94, 2), lip(a, .94, 2)), UP, col=ICE)
        polygon(scar, 0, (lip(a, .94, 2), lip(b, .94, 2), lip(b, .7, 9), lip(a, .7, 9)), UP, col=SEAM)
        if i % 2 == 0:
            isle(scar, rng, lip(a, .78, 4), 1.8, 6, slot=1, cap=0, tint=ICE, sides=5)
    for a in range(-70, 70, 7):
        q = f * a - r * .8 + UP * .18
        polygon(scar, 0, [q, q + f * 4.7 - r * 2.1, q + f * 6.7 - r * .4, q + f * 3.2 + r * .2], UP, col=SEAM)
    ctx.models["jx_movers"].append(scar)
    animate(ctx, scar.name, [key(0, base - UP * 10), key(sections[0] - 2, base - UP * 10),
                             key(sections[0] - 1.75, base), key(WAVE_END, base)])


def _falling_stones(ctx, rng):
    for name, radius in (("Meteor", 3.1), ("Spall", 1.85)):
        rock = mesh(name, "Basalt", "Lamp")
        # Two broken halves, with an incandescent core visible through the fracture.
        for side in (-1, 1):
            axis = UP * side
            turn(rock, 0, O, axis, ((.16, radius), (.71 * radius, .78 * radius), (radius, .34 * radius)), 7,
                 (.46, .38, .57))
        turn(rock, 1, O, UP, ((-.18, radius * 1.02), (.18, radius * 1.02)), 7, EMBER)
        for angle in (.2, 1.8, 3.5, 5.1):
            ray = X * cos(angle) + Z * sin(angle)
            turn(rock, 1, ray * (radius * .94), ray, ((-.3, .64), (.32, .36)), 4, WHITE_HOT)
        ctx.models["jx_movers"].append(rock)
    tail = mesh("TatteredWake", "Lamp")
    for j in range(6):
        a = j * tau / 6
        p = (X * cos(a) + Z * sin(a)) * 1.51
        turn(tail, 0, p, UP, ((.2, 1.4), (5, .82), (rng.uniform(9, 21), .04)), 4, EMBER if j % 2 else WHITE_HOT)
    ctx.models["jx_movers"].append(tail)


def _shatter(ctx, rng) -> None:
    """A broken warning circle, a double flame front and two flights of incandescent fragments."""
    warning = mesh("ImpactMark", "Lamp")
    for j in range(4):
        arc(warning, 0, O, X, Z, 4.5, .61, .14, tau * j / 4, tau * (j + .79) / 4, 5, EMBER)
    arc(warning, 0, O, X, Z, 3.1, .32, .14, steps=14, col=WHITE_HOT)
    fire = mesh("FireRing", "Lamp")
    arc(fire, 0, O, X, Z, 6, 1.2, .28, steps=24, col=WHITE_HOT)
    for j in range(24):
        a, b = j * tau / 24, (j + 1) * tau / 24
        v, w = (X * cos(theta) + Z * sin(theta) for theta in (a, b))
        peak = v * 8 + w * .5 + UP * rng.uniform(1.7, 5.5)
        for radius, direction in ((6.9, -1), (8.4, 1)):
            polygon(fire, 0, (v * radius, w * radius, peak), v * direction, col=EMBER if direction > 0 else WHITE_HOT)
    ctx.models["jx_movers"].extend((warning, fire))
    for k in range(2):
        debris = mesh(f"Shards{k}", "Basalt", "Lamp")
        for j in range(6):
            a = (2 * j + k) * tau / 12
            out = X * cos(a) + Z * sin(a)
            q = out * rng.uniform(5, 12) + UP * rng.uniform(-2, 2)
            isle(debris, rng, q, rng.uniform(.7, 1.65), rng.uniform(1.8, 3.5), cap=1, tint=EMBER, sides=4)
            turn(debris, 1, q + UP * 1.8, out, ((-.8, .26), (.8, .07)), 4, WHITE_HOT)
        ctx.models["jx_movers"].append(debris)


def _strike(ctx, d, i, fragment):
    road = ctx.world.main
    c, r, f = frame(road, d)
    sign = 1 if i % 2 else -1
    p = c + r * sign * (10.4 if fragment else 8.6)
    period = 6.4
    hit = 2.0 + ((i * 13) % 29) * .112
    kind = "Spall" if fragment else "Meteor"
    size = 3.5 if fragment else 5.65
    # Return through empty space. Never sweep the live trigger up through another part of the track.
    offsets = np.arange(70, 165, 12)
    candidates = c + np.outer(np.r_[offsets, -offsets] * sign, r)
    clearance = ctx.world.clearance(candidates[:, [0, 2]])
    away = candidates[np.argmax(clearance)]
    if clearance.max() < 52:
        raise ValueError(f"No safe return for {kind} {i}")
    source = p + UP * 260 + f * 55
    poses = [(0, source), (hit - 1.3, p + UP * 115 + f * 16), (hit - .4, p + UP * 38 + f * 4),
             (hit, p + UP * (size / 2)), (hit + .075, p - UP * 8), (hit + .2, p - UP * 110),
             (hit + .5, away - UP * 110), (hit + .51, away + UP * 260), (period, source)]
    animate(ctx, kind, [key(t, q, UP, roll) for (t, q), roll in zip(poses, (0, 0, 2, 4, 5, 6, 6, 6, tau))],
            period, hazard="Touch", aiAvoids=True, collider=[size] * 3, sound="jx_impact.ogg", soundAt=hit,
            soundVolume=.93 if not fragment else .68, soundRange=[9, 76])
    if not fragment:
        animate(ctx, "TatteredWake", [[*key(t, q), scale] for (t, q), scale in
                                      zip(poses, (0, 1, 1, 1, 0, 0, 0, 0, 0))], period)
    angle = -np.arctan2(road.spline.point(d + 1)[1] - road.spline.point(d - 1)[1], 2)
    origin = p + UP * .3
    scale = .72 if fragment else 1
    for part, phases in (("ImpactMark", ((-1.72, 0), (-1.64, 1), (-.18, 1), (0, .66), (.05, 0))),
                         ("FireRing", ((-.01, 0), (0, .26), (.14, .72), (.36, 1), (.59, 1.24), (.7, 1.3)))):
        keys = [[*key(0, origin, r, angle), 0]]
        for delay, radius in phases:
            sink = max(0, delay - .46) * 32
            keys.append([*key(hit + delay, origin - UP * sink, r, angle), radius * scale])
        keys.append([*key(hit + .76, origin - UP * 11, r, angle), 0])
        animate(ctx, part, keys, period)
    for k in range(2):
        keys = [[*key(0, p), 0]]
        for dt, y, radius in ((0, 1, .1), (.19, 6, .48), (.36, 7, .71), (.57, 4, .94), (.8, -9, 1), (.91, -16, 0)):
            q = p + UP * (y + k * sin(dt * 4) * 4)
            keys.append([*key(hit + dt, q, UP, (1 - 2 * k) * dt * 1.78), scale * radius])
        animate(ctx, f"Shards{k}", keys, period)


def _rupture(ctx, rng, d):
    """The first tear splits the sky just past the grid, within sight of the chase camera."""
    c, r, f = frame(ctx.world.main, d)
    flash = mesh("ColdLight", "Lamp")
    for i in range(13):
        a, b = 8 * i, 8 * (i + 1)
        q = f * a - r * (12 + 2 * cos(i * 3)) + UP * .21
        p = f * b - r * (12 + 2 * cos((i + 1) * 3)) + UP * .21
        polygon(flash, 0, (q, p, p + r * .8, q + r * .34), UP, col=ICE if i % 2 else SEAM)
    centre = f * 53 - r * 92 + UP * 30
    arc(flash, 0, centre, f, UP, 29, 1.7, 1.2, steps=23, col=ICE)
    arc(flash, 0, centre, f, UP, 31, 4, .9, .8, 5.93, 17, SEAM)
    ctx.models["jx_movers"].append(flash)
    animate(ctx, flash.name, [key(0, c), key(WAVE_END, c)])
    for i in range(8):
        chunk = mesh(f"Burst{i}", "Basalt", "Lamp")
        isle(chunk, rng, O, 5 + i, 15, cap=1, tint=SEAM)
        q = c + centre + UP * (21 * sin(i)) + f * (23 * cos(i))
        drift = f * (10 * cos(i)) - r * 11
        ctx.models["jx_movers"].append(chunk)
        animate(ctx, chunk.name, [key(0, q), key(.6 + .2 * i, q + drift, r, .9),
                                  key(2.4 + .21 * i, q + drift * 2 - UP * 154, r, 3.65)])


def build(ctx, at, links, faults, viaduct):
    ctx.layout["events"] = [{"name": EVENT, "lap": 2, "fraction": .5, "cue": "jx_fracture.ogg"}]
    rng = np.random.default_rng(59146)
    _rupture(ctx, rng, at[0][1])
    for i, (d, arrival) in enumerate(zip(faults, (21, 87, 144, 200, 283))):
        _shelf(ctx, rng, i, d, arrival)
    _falling_stones(ctx, rng)
    _shatter(ctx, rng)
    # Keep the grid, both jump ramps and the landing clear. Stagger the pairs along each lane.
    strikes = [at[0][k] for k in (2, 3, 4, 7, 8, 9, 12, 14, 16, 17, 18, 20, 21, 23)]
    for link in links:
        strikes.extend(np.linspace(link[0] + 108, link[-1] - 108, 6))
    strikes.extend(viaduct[k] for k in (3, 4, 5, 6, 8, 9, 10, 11))
    strikes.extend(at[-1][k] for k in (3, 4, 7, 8, 9, 10, 11, 12, 13, 14, 16, 17, 18, 19, 21, 22))
    for i, d in enumerate(strikes):
        _strike(ctx, d, i, i % 3 == 1)
