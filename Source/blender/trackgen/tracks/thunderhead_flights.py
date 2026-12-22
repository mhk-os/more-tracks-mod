# myoo-ignore: comments-in-file-header
"""Race-clock touch-and-go passes, hoists and the wind farm."""
from math import cos, sin, tau

import numpy as np

from .thunderhead_art import BLUE, GOLD, IRON, IVORY, MINT, NAVY, RED, X, Y, Z, Paint, light, mover, pose, rotation, sound, xyz


def _spin(ctx, name, centre, yaw, period=3.) -> None:
    # Rotate round local +Z, then turn the axle towards the road.
    a, b = sin(yaw/2), cos(yaw/2)
    keys = []
    for i in range(12):
        c, s = cos(tau*i/24), sin(tau*i/24)
        keys.append([period*i/12, *(centre*2), a*s, a*c, b*s, b*c])
    mover(ctx, name, 'Rotor', period, keys)


def _turbines(ctx) -> None:
    rotor = Paint('Rotor')
    for blade in range(3):
        a = tau*blade/3
        up, across = Y*cos(a)+X*sin(a), X*cos(a)-Y*sin(a)
        tip = up*11 + across*.64
        rotor.block(tip*.5, across*.72, tip*.5, Z*.25, IVORY)
        rotor.block(tip*.89, across*.75, tip*.095, Z*.29, RED)
    rotor.turn(X*0, Z, X, [(-.62, 1.26), (.8, 1.21), (1.9, .3)], [NAVY, GOLD])
    ctx.models['th_movers'].append(rotor)
    for i, (x, z, height, yaw) in enumerate(((-162, 179, 60, 1.2), (-155, 116, 49, 1.1),
                                           (-67, 218, 59, 2.4), (5, 245, 51, 2.8), (116, 205, 56, -1.5),
                                           (112, 137, 45, -1.2), (60, 60, 44, -.6))):
        p = xyz(x, height, z)
        f = X*sin(yaw) + Z*cos(yaw)
        r = np.cross(Y, f)
        mesh = Paint(f'Turbine{i}')
        mesh.turn(p, Y, X, [(-height-35, 3.8), (-15, 2.1), (-12, 2), (-9, 1.9), (-6, 1.8), (0, 1.6)],
                  [IRON, RED, IVORY, RED, IVORY])
        mesh.turn(p, f, r, [(-5, .82), (-3, 1.92), (2, 1.92), (3, .7)], [NAVY, GOLD, IRON])
        mesh.lamp(p+Y*2.15, RED)
        ctx.details.append(mesh)
        _spin(ctx, f'WindFarm{i}', p+f*3.1, yaw, 4.)
        if i in (0, 3, 5):
            sound(ctx, p-Y*17, fade=72)


def _warning(ctx, along, side, colour) -> None:
    """Mark the side the plane dips into with a pictogram and a row of inset lights."""
    road = ctx.world.main
    mesh = Paint(f'Approach{side}')
    d = along/2 - 64
    c, r, f = pose(road, d)
    foot = c-r*side*road.barrier_at(2*d)/2
    centre = foot+Y*4
    mesh.stay(foot-Y*.5, centre, .24)
    mesh.block(centre, r*2.7, Y*1.94, f*.31, colour)
    mesh.block(centre-f*.34, r*2.45, Y*1.7, f*.06, NAVY)
    for h in (-.63, .78):
        mesh.block(centre+Y*h-f*.45, r*2.06, Y*.15, f*.08, GOLD)
    for k in (-1, 1):
        mesh.block(centre+r*k*1.48-f*.46, r*.08, Y*.85, f*.07, IVORY)
    mesh.turn(centre, f, r, [(-.8, .67), (-.46, .74)], [IVORY], 10)
    mesh.block(centre-f*.83, r*.14, Y*1.23, f*.05, RED)
    # Aim the illuminated arrow at the clear half of the road.
    mesh.block(centre+Y*2.68, r*1.35, Y*.96, f*.23, NAVY)
    p = centre + Y*2.72 - r*side*.46 - f*.34
    for sign in (-1, 1):
        mesh.block(p+(r*side*.52+Y*sign*.64)*.5, r*side*.54-Y*sign*.32, Y*.17, f*.12, MINT, 'TH_Lamp')
        mesh.lamp(centre+Y*2.39+r*sign*2, GOLD, .55)
    light(ctx, centre+Y*2-f, reach=11)
    for t in range(-28, 29, 4):
        p, right, tangent = pose(road, along/2+t)
        edge = p-right*side*road.barrier_at(along+2*t)/2
        mesh.block(edge+Y*.95, right*.22, Y*.28, tangent*.69, GOLD if t%8 else colour, 'TH_Lamp')
    ctx.details.append(mesh)


def _pass(road, along: float, side: int, phase: float) -> tuple[list, list]:
    """Fly against the karts. Match the deck grade on the wheel run and bank out over the rail."""
    count = 240
    a = tau*(np.arange(count)/count + phase)
    offset = 45*np.sin(a)
    outward = 1-np.cos(a)
    # A straighter oval at touchdown leaves a full lane inside the wingtip. Turn the
    # blue plane back before the turbine farm on the inside of the circuit.
    x = -125 + side*(4.65 + (16 if side < 0 else 8)*outward**2)
    s = road.spline
    station = along - 2*offset
    z = s.point(along)[2]/2 + offset
    grade = (s.point(station-2)[:, 1] - s.point(station+2)[:, 1])/4
    height = s.point(station)[:, 1]/2 + 1.24*np.hypot(1, grade)
    height += 18*np.maximum(0, outward-.045)**1.35
    positions = np.column_stack((x, height, z))
    dx, dy, dz = (np.roll(positions, -1, axis=0)-np.roll(positions, 1, axis=0)).T
    yaw = np.arctan2(dx, dz)
    pitch = -np.arctan2(dy, np.hypot(dx, dz))
    bank = -side*.44*np.clip((outward-.15)*1.5, 0, 1)
    keys, spins = [], []
    for k in range(count):
        place = [10*k/count, *(2*positions[k])]
        keys.append([*place, *rotation(yaw[k], pitch[k], bank[k])])
        spins.append([*place, *rotation(yaw[k], pitch[k], bank[k]+tau*k/6)])
    return keys, spins


def _planes(ctx) -> None:
    """Give each wing its own thin contact box instead of filling the space around the tail."""
    prop = Paint('Propeller')
    prop.block(Z*2.54, X*.93, Y*.085, Z*.075, NAVY)
    for side in (-1, 1):
        prop.block(X*.86*side+Z*2.54, X*.08, Y*.09, Z*.08, GOLD)
    prop.turn(Z*2.34, Z, X, [(0, .22), (.37, .16), (.51, .07)], [GOLD, RED], 8)
    ctx.models['th_movers'].append(prop)
    road = ctx.world.main
    for i, (colour, z, side) in enumerate(((RED, 294, -1), (BLUE, 214, 1))):
        along = road.spline.nearest(np.array([-250., 2*z]))[0][0]
        _warning(ctx, along, side, colour)
        keys, spins = _pass(road, along, side, i*.43)
        plane = Paint(f'Biplane{i}')
        plane.turn(X*0, Z, X, [(-3, .15), (-2.2, .32), (-.44, .65), (.55, .7), (1.87, .71), (2.4, .59)],
                   [colour, IVORY, colour, colour, NAVY])
        plane.turn(Y*.46, Y, X, [(0, .55), (.31, .44), (.51, .22)], [NAVY, MINT])
        plane.block(-Z*2.48, X*1.42, Y*.095, Z*.36, colour)
        plane.block(-Z*2.45+Y*.55, X*.09, Y*.69-Z*.22, Z*.44, colour)
        plane.block(-Z*2.61+Y*.92, X*.11, Y*.12, Z*.47, IVORY)
        for k in (-1, 1):
            for j in (0, 1.1):
                plane.stay(X*2.64*k+Z*j-Y*.41, X*2.86*k+Z*j+Y*1.19, .053)
            axle = X*.79*k-Y*.91
            for j in (-.6, .84):
                plane.stay(axle, X*.35*k+Z*j-Y*.36, .065, IRON)
            plane.turn(axle, X, Y, [(-.14, .28), (-.1, .33), (.1, .33), (.14, .28)], [NAVY], 12)
            plane.turn(axle, X, Y, [(-.15, .16), (.15, .16)], [GOLD], 8)
        ctx.models['th_movers'].append(plane)
        mover(ctx, f'Flight{i}', plane.name, 10., keys, hazard='Touch', aiAvoids=True, collider=[3.72, 4.96, 11.6],
              sound='th_radial.ogg', soundRange=[9, 90], soundVolume=.72)
        for label, h in (('Lower', -.42), ('Upper', 1.2)):
            wing = Paint(f'{label}Wing{i}')
            c = Y*h+Z*.55
            wing.block(c, X*3.97, Y*.115, Z*.63, colour)
            for k in (-1, 1):
                wing.block(c+X*3.3*k, X*.24, Y*.13, Z*.65, IVORY)
                wing.block(c+X*4*k, X*.12, Y*.11, Z*.53, GOLD)
            ctx.models['th_movers'].append(wing)
            mover(ctx, wing.name, wing.name, 10., keys, hazard='Touch', aiAvoids=True, collider=[16.48, .52, 2.6])
        mover(ctx, f'Propeller{i}', prop.name, 10., spins)


def cargo(ctx, mesh: Paint, base, index: int, side: int) -> None:
    """Lower a sling into the side lane. The cables disappear into the winch housing on the way up."""
    if index == 0:
        freight = Paint('AirMail')
        freight.block(X*0, X*1.88, Y*.14, Z*1.67, NAVY)
        for sign in (-1, 1):
            freight.crate(X*sign*.88 + Y*.12, X, Z, .86)
            freight.block(X*sign*1.68+Y*.88, X*.15, Y*1.12, Z*1.71, RED)
        sling = Paint('Sling')
        for s in (-1, 1):
            for t in (-1, 1):
                sling.block(X*1.68*s + Z*1.36*t + Y*6.4, X*.09, Y*6.4, Z*.09, GOLD)
        ctx.models['th_movers'] += [freight, sling]
    c = base + X*side*4.82
    mesh.block(base+Y*12.7, X*14, Y*.48, Z*1.1, RED)
    mesh.block(c+Y*15.25, X*2.18, Y*3.1, Z*1.85, IRON)
    mesh.block(c+Y*12, X*2.51, Y*.39, Z*2, GOLD)
    for k in (-1, 1):
        mesh.block(base+X*k*12+Y*5.5, X*.53, Y*7.44, Z*.8)
    mesh.block(c+Y*.031, X*1.89, Y*.009, Z*2.39, RED)
    for dz in (-2.1, -1, 0, 1, 2.1):
        mesh.block(c+Y*.046+Z*dz, X*1.8, Y*.005, Z*.17, GOLD)
    keys = [[t, *(2*(c + Y*h)), 0, 0, 0, 1] for t, h in
            ((0, 5.3), (2.1, 5.3), (2.5, 4.9), (3.38, .36), (3.5, .2), (4.35, .2), (5.8, 5.3))]
    mover(ctx, f'Winch{index}', 'Sling', 6., keys)
    mover(ctx, f'Pallet{index}', 'AirMail', 6., keys, hazard='Stomp', aiAvoids=True,
          collider=[7.49, 4.35, 6.7], sound='th_lift.ogg', soundRange=[6, 38], soundVolume=.62)


def flights(ctx) -> None:
    _planes(ctx)
    _turbines(ctx)
