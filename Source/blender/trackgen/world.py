# myoo-ignore: comments-in-file-header
"""Roads, water and the ground height of a track, from its Track description."""
from dataclasses import replace

import numpy as np

from .spline import Spline
from .track import JumpSpec, RoadSpec, Track, WaterSpec, smooth

FAR = 1e3  # a corridor half width that keeps the ground out of a corridor
RAIL_BED = 2.6      # half width of the railway's ballast bed (times Track.size)
RAIL_BALLAST = 0.3  # how far the ground under the bed lies below the rails (times Track.size)
FORD_DEPTH = 0.4    # how far a road through a ford lies under the water (times Track.size)
# A route takes the main road's height where their corridors (out to the barriers) touch, fading out as they part
# over this distance (times Track.size).
JOIN_REACH = 12.0


class Road:
    """A road placed on its spline. Its widths are the spec's times Track.size."""

    def __init__(self, spec: RoadSpec, spline: Spline, track: Track, shortcut: bool):
        g = track.size
        self.spec = spec
        self.name = spec.name
        self.spline = spline
        self.half = spec.half * g
        self.runoff = spec.runoff * g
        self.shortcut = shortcut
        self.zones: list = []
        self.open = track.open_zones
        self.stilts = track.stilt_zones
        bridge = track.runoff_zones.get("bridge", 0.9)
        self.runoff_zones = {name: r * g for name, r in {"ramp": bridge, **track.runoff_zones}.items()}
        self.widths = None
        if spec.widths:
            along = spline.nearest(np.array(spec.points, float)[:, [0, 2]])[0]
            order = np.argsort(along)
            self.widths = (along[order], np.asarray(spec.widths, float)[order] * g)

    def half_at(self, d):
        """Half width of the drivable surface at d."""
        if self.widths is None:
            return np.full(np.shape(d), float(self.half))
        along, halves = self.widths
        d = self.spline.wrap(d)
        if self.spline.closed:
            return np.interp(d, along, halves, period=self.spline.length)
        return np.interp(d, along, halves)

    def zone(self, d):
        d = self.spline.wrap(np.asarray(d, float))
        z = np.full(d.shape, self.spec.zone, dtype=object)
        for a, b, name in self.zones:
            inside = (d >= a) & (d < b) if a <= b else (d >= a) | (d < b)
            z = np.where(inside, name, z)
        return z

    def runoff_at(self, d):
        z = self.zone(d)
        out = np.full(z.shape, float(self.runoff))
        for name, runoff in self.runoff_zones.items():
            out = np.where(z == name, runoff, out)
        return out

    def barrier_at(self, d):
        return self.half_at(d) + self.runoff_at(d)

    def bed_at(self, d):
        """Half width of the corridor the ground is levelled in, none under the stilt zones."""
        z = self.zone(d)
        return np.where(np.isin(z, self.stilts), -FAR, self.barrier_at(d))

    def bound_at(self, d):
        """Distance from the centre line beyond which the ground resets a kart. It is the barrier, an open zone's
        reach, and nowhere under the stilt zones."""
        z = self.zone(d)
        out = self.bed_at(d)
        for name, reach in self.open.items():
            out = np.where(z == name, reach, out)
        return out

    def boundaries(self) -> list[float]:
        """Distances where a zone starts or ends."""
        return sorted({float(x) for a, b, _ in self.zones for x in (a, b)})


class Water:
    def __init__(self, spec: WaterSpec):
        self.spec = spec
        self.spline = Spline(spec.points, spec.closed)

    def distance(self, xz: np.ndarray) -> np.ndarray:
        return self.spline.nearest(np.atleast_2d(xz))[1]

    def base(self, along: np.ndarray) -> np.ndarray:
        """Height the bed and the level are measured from at distances along the centre line (0 unless sloped)."""
        return self.spline.point(along)[:, 1] if self.spec.sloped else np.zeros(np.shape(along))

    def carve(self, xz: np.ndarray, h: np.ndarray) -> np.ndarray:
        """h with the bed and the sloping banks dug in."""
        w = self.spec
        along, cd = self.spline.nearest(np.atleast_2d(xz))
        base = self.base(along)
        s = smooth((cd - (w.half - 2.5)) / 3.5)
        top = base + w.level + 1.7
        bank = base + w.bed + (top - base - w.bed) * s
        o = smooth((cd - (w.half + 1)) / (w.bank - 1))
        return np.where(cd < w.half + w.bank, np.minimum(h, bank * (1 - o) + np.maximum(h, top) * o), h)


class Jump:
    """A JumpSpec placed on its road: the gap from a to b along it. Its gap, kickers and fall zone are the spec's
    times Track.size, sized for the karts like the roads."""

    def __init__(self, spec: JumpSpec, road: Road, g: float):
        far = None if spec.lip_far is None else spec.lip_far * g
        self.spec = spec = replace(spec, gap=spec.gap * g, lip=spec.lip * g, ramp=spec.ramp * g, width=spec.width * g, lip_far=far)
        self.road = road
        self.centre = float(road.spline.nearest(np.array(spec.at, float))[0][0])
        self.a = float(road.spline.wrap(self.centre - spec.gap / 2))
        self.b = float(road.spline.wrap(self.centre + spec.gap / 2))

    def lift(self, d: np.ndarray) -> np.ndarray:
        """Rise of the road at d: the full lip over the gap, falling off quadratically along each kicker."""
        off = self._off(d)
        u = np.clip(np.abs(off) - self.spec.gap / 2, 0.0, self.spec.ramp)
        far = self.spec.lip if self.spec.lip_far is None else self.spec.lip_far
        return np.where(off < 0, self.spec.lip, far) * (1.0 - u / self.spec.ramp) ** 2

    def step(self, d: np.ndarray) -> np.ndarray:
        """Half the fall up before the gap and half down beyond it, fading out 40 m past the kickers."""
        off = self._off(d)
        near = 1.0 - smooth((np.abs(off) - (self.spec.gap / 2 + self.spec.ramp + 6.0)) / 40.0)
        return np.where(off < 0, 0.5, -0.5) * self.spec.fall * near

    def _off(self, d) -> np.ndarray:
        s = self.road.spline
        off = np.asarray(d, float) - self.centre
        if s.closed:
            off = (off + s.length / 2) % s.length - s.length / 2
        return off


class World:
    def __init__(self, track: Track):
        self.track = track
        self.deck_zones = tuple(track.deck_zones) + tuple(track.stilt_zones)
        main = track.roads[0]
        self.main = Road(main, Spline(main.points, True), track, False)
        self.roads = [self.main]
        for spec in track.roads[1:]:
            pts = np.array(spec.points, float)
            for i in (0, -1):
                d, _ = self.main.spline.nearest(pts[i, [0, 2]])
                pts[i, 1] = self.main.spline.point(d[0])[1] - 0.03
            self.roads.append(Road(spec, Spline(pts, False), track, True))
        self.shortcuts = self.roads[1:]
        self.rail = None
        self.waters = [Water(w) for w in track.waters]
        self.jumps = [Jump(spec, self.road(spec.road), track.size) for spec in track.jumps]
        self.rail_bed = RAIL_BED * track.size
        for jump in self.jumps:
            s = jump.road.spline
            s.pts[:, 1] += jump.lift(s.dist) + jump.step(s.dist)
        for road in self.shortcuts:
            self._join_main(road)
        for road in self.roads:
            self._sink_fords(road)
        if track.rail:
            self.rail = Spline(self._rail_points(track.rail.points), True)
        self.finish = float(self.main.spline.nearest(np.array(track.finish_at))[0][0])
        for name, a, b, zone in track.zones:
            road = self.road(name)
            da = float(road.spline.nearest(np.array(a))[0][0])
            db = float(road.spline.nearest(np.array(b))[0][0])
            road.zones.append((da, db, zone))
        for road in self.roads:
            self._bridges(road)
        for jump in self.jumps:
            s, ramp = jump.road.spline, jump.spec.ramp
            jump.road.zones += [(float(s.wrap(jump.a - ramp)), jump.a, jump.spec.ramp_zone),
                                (jump.b, float(s.wrap(jump.b + ramp)), jump.spec.ramp_zone),
                                (jump.a, jump.b, "gap")]

    def road(self, name: str) -> Road:
        return next(r for r in self.roads if r.name == name)

    def _rail_points(self, points: list) -> np.ndarray:
        """The rail's control points, with each road stretch among them sampled every 6 m along the road."""
        out = []
        for p in points:
            if isinstance(p[0], str):
                _, name, a, b = p
                s = self.road(name).spline
                da = float(s.nearest(np.array(a, float))[0][0])
                db = float(s.nearest(np.array(b, float))[0][0])
                if s.closed and db < da:
                    db += s.length
                out += list(s.point(np.linspace(da, db, max(2, int((db - da) / 6.0) + 1))))
            else:
                out.append(np.array(p, float))
        # Where one road's stretch ends on the next one's start, the point is kept once.
        out = [q for k, q in enumerate(out) if k == 0 or np.hypot(*(q - out[k - 1])[[0, 2]]) > 0.5]
        if np.hypot(*(out[-1] - out[0])[[0, 2]]) <= 0.5:
            out.pop()
        return np.array(out)

    def _bridges(self, road: Road) -> None:
        """A bridge zone where the road crosses a water, or a ford zone where the water is fordable. A walkway on stilts
        just passes over the water."""
        d = np.arange(0.0, road.spline.length, 0.5)
        stilts = np.isin(road.zone(d), self.track.stilt_zones)
        for water in self.waters:
            cd = water.distance(road.spline.point(d)[:, [0, 2]])
            inside = (cd < water.spec.half + water.spec.bank - 0.5) & ~stilts
            edges = np.flatnonzero(np.diff(inside.astype(int)))
            zone = "ford" if water.spec.ford else "bridge"
            for s, e in zip(edges[::2], edges[1::2]):
                road.zones.append((float(d[s + 1]), float(d[e + 1]), zone))

    def _join_main(self, road: Road) -> None:
        """Eases a route's heights to the main road's along each of its ends while their corridors touch or nearly,
        fading out over JOIN_REACH as they part. So the route's surface and the ground between the two roads meet the
        main road's without a step, however long the route runs beside it. Where the route comes near the main road
        again further on it keeps its own heights."""
        s, m, g = road.spline, self.main.spline, self.track.size
        d, dist = m.nearest(s.pts[:, [0, 2]])
        gap = dist - self.main.barrier_at(d) - road.barrier_at(s.dist)
        w = smooth(1.0 - gap / (JOIN_REACH * g))
        apart = np.flatnonzero(w <= 0.0)
        if len(apart):
            w[apart[0]:apart[-1] + 1] = 0.0
        s.pts[:, 1] = s.pts[:, 1] * (1.0 - w) + (m.point(d)[:, 1] - 0.03) * w

    def _sink_fords(self, road: Road) -> None:
        """Keeps a road FORD_DEPTH under the surface of every fordable water it crosses, climbing out of it at a fifth
        towards the shore, so the water covers the whole ford."""
        s = road.spline
        for water in self.waters:
            if not water.spec.ford:
                continue
            along, cd = water.spline.nearest(s.pts[:, [0, 2]])
            ceiling = water.base(along) + water.spec.level - FORD_DEPTH * self.track.size
            ceiling += np.maximum(cd - (water.spec.half - 5.0), 0.0) * 0.2
            s.pts[:, 1] = np.minimum(s.pts[:, 1], ceiling)

    def clearance(self, xz: np.ndarray, rail: bool = True) -> np.ndarray:
        """How far points are outside every road's barrier (negative inside a drivable corridor), and with rail outside
        the railway's bed as well."""
        xz = np.atleast_2d(xz)
        best = np.full(len(xz), np.inf)
        for road in self.roads:
            d, dist = road.spline.nearest(xz)
            best = np.minimum(best, dist - road.barrier_at(d))
        if rail and self.rail is not None:
            best = np.minimum(best, self.rail.nearest(xz)[1] - self.rail_bed - 0.5)
        return best

    def bound_clearance(self, xz: np.ndarray) -> np.ndarray:
        """How far points are outside the ground where karts may drive (Road.bound_at, the railway's bed)."""
        xz = np.atleast_2d(xz)
        best = np.full(len(xz), np.inf)
        for road in self.roads:
            d, dist = road.spline.nearest(xz)
            best = np.minimum(best, dist - road.bound_at(d))
        if self.rail is not None:
            best = np.minimum(best, self.rail.nearest(xz)[1] - self.rail_bed - 0.5)
        return np.minimum(best, self.track.open_ground(xz), out=best)

    def off_road(self, xz: np.ndarray) -> np.ndarray:
        """How far points are beyond the edge of every road's drivable surface (negative on a road)."""
        xz = np.atleast_2d(xz)
        best = np.full(len(xz), np.inf)
        for road in self.roads:
            d, dist = road.spline.nearest(xz)
            best = np.minimum(best, dist - road.half_at(d))
        return best

    def water_distance(self, xz: np.ndarray) -> np.ndarray:
        """Distance to the nearest water edge (negative on the water), inf without water."""
        xz = np.atleast_2d(xz)
        best = np.full(len(xz), np.inf)
        for water in self.waters:
            best = np.minimum(best, water.distance(xz) - water.spec.half)
        return best

    def water_level(self, xz: np.ndarray) -> np.ndarray:
        """Height of the water surface over points (the sea's level everywhere), -inf where there is none."""
        xz = np.atleast_2d(xz)
        out = np.full(len(xz), -np.inf)
        for water in self.waters:
            if water.spec.material:
                along, cd = water.spline.nearest(xz)
                level = water.base(along) + water.spec.level
                out = np.where(cd < water.spec.half + water.spec.bank, np.maximum(out, level), out)
        if self.track.sea:
            out = np.maximum(out, self.track.sea["level"])
        return out

    def natural(self, xz: np.ndarray) -> np.ndarray:
        return self.track.natural(np.atleast_2d(xz))

    def corridors(self):
        """Each road and the railway as (spline, half width of its levelled bed at the distances d, depth of the ground
        under it at d, whether d lies in a flush zone, half width of its surface at d)."""
        below, flush = self.track.terrain_below_road, self.track.flush_zones
        out = []
        for road in self.roads:
            def flush_at(d, road=road):
                return np.isin(road.zone(d), flush)

            def depth(d, road=road):
                zones = road.zone(d)
                # Leave clearance under steep tarmac, but keep the step back from playable ground under 10 cm.
                limit = .09 / self.track.scale
                bed = np.where(np.isin(zones, tuple(road.open)), limit, below) if below > limit and road.open else below
                return np.where(np.isin(zones, flush), 0., bed)

            out.append((road.spline, road.bed_at, depth, flush_at, road.half_at))
        if self.rail is not None:
            ballast = RAIL_BALLAST * self.track.size
            out.append((self.rail, lambda d: np.full(np.shape(d), self.rail_bed), lambda d: np.full(np.shape(d), ballast),
                        lambda d: np.zeros(np.shape(d), bool), lambda d: np.full(np.shape(d), self.rail_bed)))
        return out

    def height(self, xz: np.ndarray) -> np.ndarray:
        """Ground height with road corridors levelled below the roads and the water dug in.

        Inside a corridor the ground lies under the lowest road there, and stays flat for a cell and a half beyond the
        barrier, so no terrain triangle rises inside it. Between corridors it slopes from one road's height to the
        other's, weighted by how close each is, so the legs of a switchback each get their own level. In a flush zone
        the ground is the road, so it lies at the road's height, though never above another road there: under its
        surface as deep as anywhere, under its run-off just below that.
        """
        xz = np.atleast_2d(xz)
        natural = self.natural(xz)
        inside = np.full(len(xz), np.inf)
        flush = np.full(len(xz), np.inf)
        cap = np.full(len(xz), np.inf)
        weighted = np.zeros(len(xz))
        weights = np.zeros(len(xz))
        blend = np.ones(len(xz))
        margin = 1.5 + 1.2 * self.track.cell
        for spline, bed, below, flush_at, half in self.corridors():
            d, dist = spline.nearest(xz)
            edge = dist - (bed(d) + margin)
            t = smooth(edge / self.track.road_blend)
            top = spline.point(d)[:, 1]
            y = top - below(d)
            within = edge <= 0
            level_road = within & flush_at(d)
            inside = np.where(within, np.minimum(inside, y), inside)
            flush = np.where(level_road, np.minimum(flush, y), flush)
            under = np.where(dist < half(d), y, top - 0.075 * self.track.size)
            cap = np.where(within & ~level_road, np.minimum(cap, under), cap)
            w = np.where(t < 1, 1.0 / (np.maximum(edge, 0.0) + 1.0) ** 4, 0.0)
            weighted += w * y
            weights += w
            blend = np.minimum(blend, t)
        level = np.where(np.isfinite(inside), inside, weighted / np.maximum(weights, 1e-12))
        level = np.where(np.isfinite(flush), np.minimum(flush, cap), level)
        h = np.where(blend < 1, level * (1 - blend) + natural * blend, natural)
        for water in self.waters:
            h = water.carve(xz, h)
        return h
