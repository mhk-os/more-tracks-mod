# myoo-ignore: comments-in-file-header
"""Road surfaces with kerbs, shoulders, gutters, run-off and skirts, the barriers beside them, bridge decks and their
piers, the gaps of jumps and the cut-out decals that blend one surface into the next and fray the edges of dirt roads."""
import numpy as np

from .meshdata import MeshData
from .track import DUST, PHYSICS, SOUNDS
from .world import Road, World

CURB_W = 0.9
CURB_LIFT = 0.03
SHOULDER_W = 0.7
GUTTER_W = 0.6
RUNOFF_DROP = 0.02
SKIRT_W = 2.6
SKIRT_DROP = 0.95
CURB_CURVATURE = 1 / 55
# On the inside of a bend nothing of the road's cross-section (kerb, run-off, barrier) reaches further from the centre
# line than this share of the bend's radius, so in a hairpin they do not fold back over themselves.
INNER_REACH = 0.9
POST_SPACING = 3.0
WALL_STYLES = {
    "hedge": ("Hedge", .8, 0, 1.05, 1.5),
    "wall": ("Wall", .45, -.1, 1, 2),
    "rockwall": ("RockWall", .9, -.2, .8, 2.5),
}
RAIL_STYLES = {
    "rail": ("Rail", "Rail", (.55,), .32, .12),
    "rope": ("Wood", "Rope", (.7,), .06, .14),
    "woodrail": ("Wood", "WoodRail", (.62,), .22, .2),
    "fence": ("Wood", "WoodRail", (.45, .92), .16, .16),
}
WALL_BOTTOM, WALL_TOP = -1.2, 2.4
DECK = 0.9
DECAL_LIFT = 0.012
CURTAIN_TOP = 14.0    # top of the reset curtain over the barriers
RAIL_OPENING = 3.4    # barrier posts closer to the railway's centre line than this are left out
# Kerbs, shoulders, run-off and skirts of a road that lie under another road's surface sink this far below it, where
# within LEVEL of its height.
UNDER, LEVEL = 0.05, 1.5
MEET = 0.01  # a route's side strips under the main road's run-off lie just this far below it, meeting it at its edge
# On the inside of a tight bend the cross-section reaches from the ring's height to one height for the whole bend
# (Ring.pivot) over its outer PIVOT_SHARE of the reach, so the strips of the rings, crowded together there, lie level
# rather than climbing over each other.
PIVOT_SHARE = 0.25
FADE_LENGTH = 7.0
JUNCTION_FADE = 5.0
EDGE_IN, EDGE_OUT = 0.6, 1.4  # a soft edge reaches this far onto the road and onto the run-off
PIER_SPACING = 7.5
CHUNK = 160.0  # road visual chunk length (m), one object and one lightmap rect each
REACH = 17.0   # lateral reach of a chunk's lightmap UVs
LANES = (-1.0, -0.5, 0.0, 0.5, 1.0)
# Cross-section of a snow bank as pairs of metres out from the barrier's line and height. It has a steep face on the
# line and rounds over to a gentle back.
SNOWBANK = ((-0.03, -0.3), (0.0, 0.5), (0.07, 0.82), (0.28, 1.0), (0.65, 0.96), (1.1, 0.68), (1.6, 0.25), (2.0, -0.3))


class Ring:
    __slots__ = ("d", "c", "r", "n", "half", "barrier", "zone", "curb", "inner", "reach", "pivot")

    def at(self, lat: float, y: float = 0.0) -> np.ndarray:
        """Point at lateral offset lat (right positive) and height y over the centre line, held within the reach on
        the inside of a bend and easing to the bend's pivot height towards it."""
        inward = lat * self.inner
        base = float(self.c[1])
        start = (1.0 - PIVOT_SHARE) * self.reach
        if inward > start:
            f = min((inward - start) / (PIVOT_SHARE * self.reach), 1.0)
            base += (self.pivot - base) * f * f * (3.0 - 2.0 * f)
        if inward > self.reach:
            lat = self.inner * self.reach
        p = self.c + self.r * lat
        return np.array([p[0], base + y, p[2]])


def samples(road: Road) -> np.ndarray:
    """Distances of the rings along a road, closer in bends, with a ring on every zone boundary."""
    s = road.spline
    out, d = [], 0.0
    while d < s.length:
        out.append(d)
        radius = 1 / max(abs(float(s.curvature(d))), 1e-4)
        d += float(np.clip(radius / 9, 1.25, 4.0))
    out.append(s.length)
    ds = np.unique(np.concatenate([out, [b for b in road.boundaries() if 0.0 < b < s.length]]))
    return ds[np.concatenate([[True], np.diff(ds) > 0.05])]


class Roads:
    def __init__(self, world: World):
        self.world = world
        self.track = world.track
        self.decks = world.deck_zones
        self.g = self.track.size
        m = self.track.mat
        # Run-off vertices of the road meshes, coloured afterwards like the terrain: (mesh, vertex index).
        self.tinted: list[tuple[MeshData, int]] = []
        self.chunks: list[MeshData] = []
        self.barriers = MeshData("Barriers", [])
        self.decals = MeshData("RoadDecals", [])
        self.cols: dict[str, MeshData] = {}
        # Side-strip vertices that sink under other roads once every road is built: (mesh, vertex index, road).
        self.sinkable: list[tuple[MeshData, int, Road]] = []
        # Stretches (d from, d to) of each road whose surface, and whose side strips, were built.
        self.built: dict[str, tuple[list, list]] = {road.name: ([], []) for road in world.roads}
        # The tight bends of each road, whose inside reaches no further than its side strips, as (d from, d to, height).
        self.bends: dict[str, list] = {road.name: self._tight_bends(road) for road in world.roads}
        self.wall_col = self.col_named("Walls")
        self.runoff_col = self.col(self.track.runoff_physics)
        self.runoff = m(self.track.runoff_material)
        for road in world.roads:
            ds = samples(road)
            rings = [self._ring(road, float(d)) for d in ds]
            self._surface(road, rings)
            self._transitions(road, rings)
            self._soft_edges(road, rings)
            for side in (-1.0, 1.0):
                self._barrier(road, side)
            self._bridges(road, rings)
        for jump in world.jumps:
            self._drop(jump)
        self._sink_under_others()

    def col_named(self, name: str) -> MeshData:
        if name not in self.cols:
            self.cols[name] = MeshData(f"COL_{name}", ["COL"])
        return self.cols[name]

    def col(self, physics: str) -> MeshData:
        """Collision mesh of the physics (a key of PHYSICS)."""
        return self.col_named(physics)

    def physics(self) -> dict:
        """The collision meshes' physics by object name, for the scene assembly: kind, friction, the offroad flag,
        the dust and the surface sound. The terrain feels like the run-off."""
        out = {}
        for name, mesh in self.cols.items():
            if len(mesh) and name in PHYSICS:
                kind, lateral, roll, offroad = PHYSICS[name]
                entry = {"kind": kind, "lateral": lateral, "roll": roll, "offroad": offroad}
                if name in DUST:
                    colour, base, speed = DUST[name]
                    entry["dust"] = {"colour": list(self.track.dust_colours.get(name, colour)), "base": base, "speed": speed}
                if name in SOUNDS:
                    entry["sound"] = SOUNDS[name]
                out[mesh.name] = entry
        out["COL_Terrain"] = out[self.runoff_col.name]
        out["COL_Walls"] = {"kind": "Wall"}
        out["COL_Drop"] = {"kind": "Drop"}
        out["COL_Bounds"] = {"kind": "Deadly"}
        return out

    def surface_of(self, road: Road, zone: str) -> str:
        surfaces = self.track.surfaces
        if zone == "ramp":
            return surfaces.get("ramp", surfaces.get("bridge", surfaces[road.spec.zone]))
        return surfaces.get(zone, surfaces[road.spec.zone])

    # Other road nearest to p, and the horizontal distance to its centre line.
    def _other(self, road: Road, p: np.ndarray):
        best = (None, 0.0, np.inf)
        for r in self.world.roads:
            if r is not road:
                d, dist = r.spline.nearest(p[[0, 2]])
                if dist[0] < best[2]:
                    best = (r, float(d[0]), float(dist[0]))
        return best

    def _hidden(self, road: Road, p: np.ndarray) -> bool:
        """Whether a soft edge's decal at p would lie over another road's surface. Surfaces and side strips are all
        kept, sinking under the other road instead (_sink_under_others), so no gap opens between them."""
        other, od, dist = self._other(road, p)
        return other is not None and dist < float(other.half_at(od))

    def _ring(self, road: Road, d: float) -> Ring:
        s = road.spline
        r = Ring()
        r.d = d
        r.c = s.point(d)
        r.r = s.right(d)
        along = s.point(d + 1.0) - s.point(d - 1.0)
        along /= np.linalg.norm(along)
        n = np.cross(along, r.r)
        r.n = n / np.linalg.norm(n)
        r.half = float(road.half_at(d))
        r.barrier = float(road.barrier_at(d))
        r.zone = road.zone(d).item()
        r.curb = False
        bend = float(s.curvature(d))
        r.inner = 1.0 if bend > 0 else -1.0
        r.reach = INNER_REACH / max(abs(bend), 1e-6)
        r.pivot = next((h for a, b, h in self.bends[road.name] if a <= d <= b), float(r.c[1]))
        if not road.shortcut and r.zone in self.track.curb_zones:
            r.curb = any(abs(float(s.curvature(d + k))) > CURB_CURVATURE for k in (-8, -4, 0, 4, 8))
        return r

    def _tight_bends(self, road: Road) -> list[tuple[float, float, float]]:
        """Stretches where the inside of the bend is closer than the side strips reach out (kerb, run-off, skirt), each
        with the height of its middle, the pivot the inside of its rings eases to (Ring.at)."""
        s, g = road.spline, self.g
        d = samples(road)
        bend = s.curvature(d)
        reach = INNER_REACH / np.maximum(np.abs(bend), 1e-6)
        tight = reach < road.barrier_at(d) + (0.6 + SKIRT_W) * g
        out = []
        k = 0
        while k < len(d):
            if not tight[k]:
                k += 1
                continue
            j = k
            while j + 1 < len(d) and tight[j + 1] and np.sign(bend[j + 1]) == np.sign(bend[k]):
                j += 1
            out.append((float(d[k]), float(d[j]), float(s.point((d[k] + d[j]) / 2)[1])))
            k = j + 1
        return out

    def _chunk(self, road: Road, d: float) -> tuple[MeshData, float]:
        index = int(d // CHUNK)
        name = f"Road_{road.name}_{index:02d}"
        for c in self.chunks:
            if c.name == name:
                return c, index * CHUNK
        c = MeshData(name, [])
        self.chunks.append(c)
        return c, index * CHUNK

    def surface_uv(self, surface: str):
        """UV of a surface at lateral offset lat on ring r: spanning the road's width for the lined surfaces (mirrored
        beyond its edges), else tiled on the ground."""
        along = self.track.surface_across.get(surface)
        if along:
            along *= self.g

            def across(r, lat, q):
                u = (lat + r.half) / (2 * r.half)
                return (-u if u < 0 else 2 - u if u > 1 else u), r.d / along
            return across
        tile = self.track.surface_tiles.get(surface, 6.0) * self.g
        return lambda r, lat, q: (lat / tile, r.d / tile)

    def segment_zone(self, road: Road, a: Ring, b: Ring) -> str:
        """Zone of the stretch between two rings, the one at its middle (rings sit on every zone boundary)."""
        return a.zone if a.zone == b.zone else road.zone((a.d + b.d) / 2).item()

    def _surface(self, road: Road, rings: list) -> None:
        for a, b in zip(rings[:-1], rings[1:]):
            mesh, d0 = self._chunk(road, a.d)
            span = min(CHUNK, road.spline.length - d0) + 5.0

            def lm(r: Ring, lat: float):
                reach = REACH * self.g
                return (np.clip((r.d - d0) / span, 0, 1) * 0.98 + 0.01, np.clip((lat + reach) / (2 * reach), 0, 1) * 0.98 + 0.01)

            self._segment(road, mesh, a, b, lm)

    def _lanes(self, mesh, slot, a, b, uv, lm, colour, lift=0.0, sink=None) -> None:
        """Surface across the road in lanes (so vertex colour can vary across it), clockwise from above."""
        cols = []
        for r in (a, b):
            row = []
            for k in LANES:
                lat = k * r.half
                q = r.at(lat, lift)
                i = mesh.vertex(q, r.n, uv(r, lat, q), lm(r, lat) if lm else (0, 0), colour(r, lat, q))
                if sink is not None:
                    self.sinkable.append((mesh, i, sink))
                row.append(i)
            cols.append(row)
        for k in range(len(LANES) - 1):
            mesh.quad(slot, cols[0][k], cols[1][k], cols[1][k + 1], cols[0][k + 1])

    def _segment(self, road: Road, mesh: MeshData, a: Ring, b: Ring, lm) -> None:
        zone = self.segment_zone(road, a, b)
        if zone == "gap":
            return
        surface = self.surface_of(road, zone)
        physics = self.track.surface_physics.get(surface, "Wood" if surface == "Planks" else "Road")
        # A route's surface sinks under the main road's where they overlap, like the side strips. Its collision is laid
        # in the same lanes, so it sinks the same way.
        sink = road if road.shortcut else None
        no_uv, white = (lambda r, lat, q: (0, 0)), (lambda r, lat, q: (1, 1, 1))
        if zone in self.track.flush_zones:
            # The ground, levelled to the road's height there (World.corridors), shows as the road. The road's
            # collision stays, so it joins the road on either side without a step.
            self._lanes(self.col(physics), 0, a, b, no_uv, None, white, sink=sink)
            return
        deck = zone in self.decks
        built_surface, built_sides = self.built[road.name]
        built_sides.append((a.d, b.d))
        built_surface.append((a.d, b.d))
        tinted = surface in self.track.tinted_surfaces
        colour = self._wear if tinted else white
        self._lanes(mesh, mesh.slot(self.track.mat(surface)), a, b, self.surface_uv(surface), lm, colour, sink=sink)
        self._lanes(self.col(physics), 0, a, b, no_uv, None, white, sink=sink)
        g = self.g
        drop = RUNOFF_DROP * g
        runoff = mesh.slot(self.track.mat(self.track.runoff_surfaces[zone])) if zone in self.track.runoff_surfaces else mesh.slot(self.runoff)
        for side in (-1.0, 1.0):
            edge_a, edge_b = self._edges(road, mesh, a, b, side, zone, lm)
            end_a, end_b = max(a.barrier, edge_a) + 0.6 * g, max(b.barrier, edge_b) + 0.6 * g
            if deck:
                slot, world_uv = mesh.slot(self.track.mat(self.track.surfaces.get("bridge_walk", "Wall"))), 3.0 * g
            else:
                slot, world_uv = runoff, 10.0 * g
            self._side(mesh, slot, a, b, side, edge_a, end_a, edge_b, end_b, -drop, -drop,
                       lambda r, lat, q, s=world_uv: (q[0] / s, q[2] / s), lm, tinted=not deck, sink=road)
            walk = "Wood" if self.track.surfaces.get("bridge_walk") == "Planks" else "Road"
            zone_runoff = self.track.runoff_zone_physics.get(zone)
            col = self.col(walk) if deck else self.col(zone_runoff) if zone_runoff else self.runoff_col
            self._side(col, 0, a, b, side, edge_a, end_a, edge_b, end_b, -drop, -drop, None, None, sink=road)
            skirt = SKIRT_W * g
            if not deck:
                self._side(mesh, runoff, a, b, side, end_a, end_a + skirt, end_b, end_b + skirt,
                           -drop, -SKIRT_DROP * g, lambda r, lat, q: (q[0] / (10.0 * g), q[2] / (10.0 * g)), lm, tinted=True,
                           sink=road)

    def _edges(self, road: Road, mesh: MeshData, a: Ring, b: Ring, side: float, zone: str, lm) -> tuple[float, float]:
        """Kerb, shoulder or gutter beside the surface on one side. Returns where the run-off starts at a and at b."""
        t, g = self.track, self.g
        edge_a, edge_b = a.half, b.half
        if a.curb or b.curb:
            parts = (("Kerb", CURB_W * g, CURB_LIFT * g, -RUNOFF_DROP / 2 * g, lambda r, lat, q: (abs(lat) - r.half, r.d / (3.6 * g)),
                      self.col("Road")),)
        elif road.shortcut or zone in self.decks:
            parts = ()
        elif zone in t.gutter_zones:
            parts = (("Gutter", GUTTER_W * g, 0.0, -0.005 * g, lambda r, lat, q: (r.d / (1.2 * g), (abs(lat) - r.half) / (0.6 * g)),
                      self.col("Road")),)
        elif zone in t.shoulder_zones:
            parts = (("Gravel", SHOULDER_W * g, -0.01 * g, -RUNOFF_DROP * g, lambda r, lat, q: (abs(lat) / (2.0 * g), r.d / (2.0 * g)),
                      self.runoff_col),)
        else:
            parts = ()
        for name, width, y_in, y_out, uv, col in parts:
            self._side(mesh, mesh.slot(t.mat(name)), a, b, side, edge_a, edge_a + width, edge_b, edge_b + width, y_in, y_out, uv, lm,
                       sink=road)
            self._side(col, 0, a, b, side, edge_a, edge_a + width, edge_b, edge_b + width, y_in, y_out, None, None, sink=road)
            edge_a += width
            edge_b += width
        return edge_a, edge_b

    @staticmethod
    def _wear(r: Ring, lat: float, q: np.ndarray) -> tuple:
        """Darker wheel tracks and edges, with slow variation along the road."""
        rel = abs(lat) / r.half
        shade = 0.95 + 0.04 * np.sin(r.d / 9.0) * np.cos(r.d / 23.0 + 1.0)
        if 0.3 < rel < 0.7:
            shade -= 0.07
        elif rel > 0.9:
            shade -= 0.1
        return shade, shade * 0.99, shade * 0.97

    def _vertex(self, mesh, p, n, uv, lm_uv, tinted, sink=None):
        i = mesh.vertex(p, n, uv, lm_uv)
        if tinted:
            self.tinted.append((mesh, i))
        if sink is not None:
            self.sinkable.append((mesh, i, sink))
        return i

    def _side(self, mesh, slot, a, b, side, ia, oa, ib, ob, y_in, y_out, uv, lm, tinted=False, sink=None):
        pts = ((a, side * ia, y_in), (b, side * ib, y_in), (b, side * ob, y_out), (a, side * oa, y_out))
        idx = []
        for r, lat, y in pts:
            q = r.at(lat, y)
            idx.append(self._vertex(mesh, q, r.n, uv(r, lat, q) if uv else (0, 0), lm(r, lat) if lm else (0, 0), tinted, sink))
        if side > 0:
            mesh.quad(slot, *idx)
        else:
            mesh.quad(slot, idx[0], idx[3], idx[2], idx[1])

    def _sink_under_others(self) -> None:
        """Lowers each road's side strips UNDER below another road's surface where it covers them. A route's side
        strips under the main road move to just below it, up or down: UNDER below its surface, MEET below its run-off
        and out over its skirt. So they meet the main road's at its edges, and a strip reaching out from under the
        other road keeps its own height there. Where two roads meet the ground between them has no gap and no lip."""
        g = self.g
        by_road: dict[str, tuple] = {}
        for mesh, i, road in self.sinkable:
            by_road.setdefault(road.name, (road, []))[1].append((mesh, i))
        for road, items in by_road.values():
            pts = np.array([mesh.v[i] for mesh, i in items])
            y = pts[:, 1].copy()
            covered_any = np.zeros(len(y), bool)
            meets = []
            for other in self.world.roads:
                if other is road:
                    continue
                d, dist = other.spline.nearest(pts[:, [0, 2]])
                top = other.spline.point(d)[:, 1]
                near = np.abs(pts[:, 1] - top) < LEVEL * g
                surface, sides = self.built[other.name]
                covered = near & self._within(d, surface) & (dist < other.half_at(d))
                if road.shortcut and not other.shortcut:
                    beside = near & self._within(d, sides) & (dist < other.barrier_at(d) + (0.6 + SKIRT_W) * g)
                    meets += [(covered, top - UNDER * g), (beside & ~covered, top - (RUNOFF_DROP + MEET) * g)]
                    continue
                covered_any |= covered
                y = np.where(covered, np.minimum(y, top - UNDER * g), y)
            for where, height in meets:
                y = np.where(where & ~covered_any, height, y)
            for (mesh, i), h in zip(items, y):
                x, _, z = mesh.v[i]
                mesh.v[i] = (x, float(h), z)

    @staticmethod
    def _within(d: np.ndarray, stretches: list) -> np.ndarray:
        """Whether each distance lies in one of the stretches (d from, d to)."""
        if not stretches:
            return np.zeros(len(d), bool)
        spans = np.array(sorted(stretches))
        k = np.searchsorted(spans[:, 0], d, side="right") - 1
        return (k >= 0) & (d <= spans[np.maximum(k, 0), 1])

    def _transitions(self, road: Road, rings: list) -> None:
        """Decals where the surface changes: the surface that comes first in Track.fade_surfaces patched over the other
        near the boundary, and a shortcut's surface dragged onto the road it joins. Decks of bridges and jumps keep a
        clean edge, being built on rather than worn into the ground."""
        segs = list(zip(rings[:-1], rings[1:]))
        zones = [self.segment_zone(road, a, b) for a, b in segs]
        surfaces = [self.surface_of(road, z) for z in zones]
        order = self.track.fade_surfaces
        joins = [0, *(k for k in range(1, len(surfaces)) if surfaces[k] != surfaces[k - 1]), len(surfaces)]
        for left, k, right in zip(joins, joins[1:], joins[2:]):
            before, after = surfaces[k - 1], surfaces[k]
            if "gap" in (zones[k - 1], zones[k]):
                continue
            if zones[k - 1] in self.decks or zones[k] in self.decks:
                continue
            fading = [s for s in (before, after) if s in order]
            if not fading:
                continue
            decal = min(fading, key=order.index)
            into_new = decal == before
            sign = 1.0 if into_new else -1.0
            # At short crossings two opposing decals would otherwise cover the same triangles.
            reach = abs(rings[right if into_new else left].d - rings[k].d) / 2
            ds = rings[k].d + sign * np.linspace(0.0, min(reach, FADE_LENGTH * self.g), 8)
            strip = [self._ring(road, float(d)) for d in ds]
            fade = np.linspace(1.0, 0.5, len(strip))
            self._decal_strip(decal, strip if into_new else strip[::-1], fade if into_new else fade[::-1])
        if road.shortcut:
            self._junction(road, rings, surfaces)

    def _decal_strip(self, surface: str, strip: list, alpha) -> None:
        slot = self.decals.slot(self.track.mat(surface + "_Fade"))
        uv = self.surface_uv(surface)
        for (a, fa), (b, fb) in zip(zip(strip[:-1], alpha[:-1]), zip(strip[1:], alpha[1:])):
            fade = {id(a): fa, id(b): fb}
            self._lanes(self.decals, slot, a, b, uv, None, lambda r, lat, q, f=fade: (1, 1, 1, f[id(r)]), DECAL_LIFT * self.g)

    def _soft_edges(self, road: Road, rings: list) -> None:
        """Ragged edges of the dirt, sand and snow roads: a strip of the surface's fading decal from just inside its
        edge out onto the run-off, opaque inside and thinning out beyond the edge."""
        soft, g = self.track.soft_edges, self.g
        for a, b in zip(rings[:-1], rings[1:]):
            zone = self.segment_zone(road, a, b)
            surface = self.surface_of(road, zone)
            if surface not in soft or zone in self.decks or zone == "gap" or a.curb or b.curb:
                continue
            uv = self.surface_uv(surface)
            slot = self.decals.slot(self.track.mat(surface + "_Fade"))
            for side in (-1.0, 1.0):
                if self._hidden(road, (a.c + b.c) / 2 + a.r * side * (a.half + g)):
                    continue
                cols = []
                for r in (a, b):
                    row = []
                    for lat, y, alpha in ((r.half - EDGE_IN * g, 0.0, 1.0), (r.half, 0.0, 0.88), (r.half + EDGE_OUT * g, -RUNOFF_DROP * g, 0.5)):
                        q = r.at(side * lat, y + 0.5 * DECAL_LIFT * g)
                        row.append(self.decals.vertex(q, r.n, uv(r, side * lat, q), (0, 0), (1, 1, 1, alpha)))
                    cols.append(row)
                for k in range(2):
                    i0, i1, j0, j1 = cols[0][k], cols[0][k + 1], cols[1][k], cols[1][k + 1]
                    if side > 0:
                        self.decals.quad(slot, i0, j0, j1, i1)
                    else:
                        self.decals.quad(slot, i0, i1, j1, j0)

    def _junction(self, road: Road, rings: list, surfaces: list) -> None:
        main, fade = self.world.main, JUNCTION_FADE * self.g
        for a, b, surface in zip(rings[:-1], rings[1:], surfaces):
            mid = (a.c + b.c) / 2
            d, dist = main.spline.nearest(mid[[0, 2]])
            main_half = float(main.half_at(d[0]))
            if dist[0] > main_half + 0.3 or dist[0] < main_half - fade - 2:
                continue
            if surface + "_Fade" not in self.fade_materials():
                continue
            slot = self.decals.slot(self.track.mat(surface + "_Fade"))
            uv = self.surface_uv(surface)

            def colour(r, lat, q, h=main_half):
                _, dm = main.spline.nearest(q[[0, 2]])
                return 1, 1, 1, 0.5 + 0.5 * float(np.clip((dm[0] - (h - fade)) / fade, 0, 1))

            cols = []
            for r in (a, b):
                row = []
                for k in LANES:
                    lat = k * r.half
                    q = r.c + r.r * lat
                    dq, _ = main.spline.nearest(q[[0, 2]])
                    q[1] = main.spline.point(dq[0])[1] + 1.5 * DECAL_LIFT * self.g
                    row.append(self.decals.vertex(q, (0, 1, 0), uv(r, lat, q), (0, 0), colour(r, lat, q)))
                cols.append(row)
            for k in range(len(LANES) - 1):
                self.decals.quad(slot, cols[0][k], cols[1][k], cols[1][k + 1], cols[0][k + 1])

    def fade_materials(self) -> set:
        return {s + "_Fade" for s in self.track.fade_surfaces}

    def _barrier_point(self, road: Road, d: float, side: float) -> tuple[np.ndarray, float]:
        """The barrier's foot at d on one side, and how far it lies outside the nearest other road's barrier (negative
        inside that road's corridor)."""
        r = self._ring(road, d)
        p = r.at(side * r.barrier, -RUNOFF_DROP * self.g)
        other, od, dist = self._other(road, p)
        return p, (np.inf if other is None else dist - float(other.barrier_at(od)))

    def _crossing(self, road: Road, outside: float, inside: float, side: float) -> np.ndarray:
        """Where the barrier between the distances outside and inside meets the other road's barrier (bisection)."""
        for _ in range(14):
            mid = (outside + inside) / 2
            if self._barrier_point(road, mid, side)[1] > 0:
                outside = mid
            else:
                inside = mid
        return self._barrier_point(road, (outside + inside) / 2, side)[0]

    def _barrier(self, road: Road, side: float) -> None:
        """Posts every POST_SPACING metres and on every zone boundary, in runs broken over the gap of a jump, along the
        open zones and where another road's corridor begins. A run ends exactly on that road's barrier, so the two
        barriers meet without a hole between them."""
        def bare(z: str) -> bool:
            return z == "gap" or z in self.track.open_zones

        s = road.spline
        ds = np.unique(np.concatenate([np.arange(0.0, s.length, POST_SPACING * self.g), road.boundaries(), [s.length]]))
        ds = ds[(ds >= 0) & (ds <= s.length)]
        runs, run, kept = [], [], []
        prev = None
        for d in ds:
            d = float(d)
            gap = bare(road.zone(d - 0.01).item()) and bare(road.zone(d + 0.01).item())
            p, excess = self._barrier_point(road, d, side)
            covered = excess <= 0
            kept.append(not (gap or covered))
            zone = road.zone(d + 0.01).item() if d < s.length else road.zone(d - 0.01).item()
            if prev is not None:
                prev_d, prev_out = prev
                if prev_out and covered:
                    run.append((self._crossing(road, prev_d, d, side), zone))
                elif not prev_out and not (gap or covered) and not bare(road.zone(d - 0.01).item()):
                    run.append((self._crossing(road, d, prev_d, side), zone))
            if gap or covered:
                runs.append(run)
                run = []
            else:
                run.append((p, zone))
            prev = (d, not (gap or covered))
        runs.append(run)
        # The loop's last post stands where its first does, so the runs through the start join up.
        if s.closed and len(runs) > 1 and kept[0] and kept[-1]:
            runs[0] = runs[-1][:-1] + runs[0]
            runs.pop()
        for run in runs:
            self._emit(run, side)

    def _emit(self, run, side: float) -> None:
        """The barrier's look, its wall collision and above that a reset curtain, so a kart thrown over the barrier is
        put back on the track before it lands outside. Where the railway crosses the barrier only the look is left
        out, so the train passes through an opening while the karts still meet the wall. side is the side of the road
        the run stands on (+1 right of the driving direction)."""
        styles = self.track.barrier_styles
        bounds = self.col_named("Bounds")
        rail = self.world.rail
        spans = []
        current = None
        for (a, za), (b, zb) in zip(run, run[1:]):
            if np.linalg.norm(b - a) < 0.05:
                continue
            zone = za
            if "bridge" in (za, zb):
                zone = "bridge"
            g = self.g
            lo, hi, top = np.array([0, WALL_BOTTOM * g, 0]), np.array([0, WALL_TOP * g, 0]), np.array([0, CURTAIN_TOP * g, 0])
            self.wall_col.flat_quad(0, (a + lo, a + hi, b + hi, b + lo), ((0, 0),) * 4)
            self.wall_col.flat_quad(0, (b + lo, b + hi, a + hi, a + lo), ((0, 0),) * 4)
            bounds.flat_quad(0, (a + hi, a + top, b + top, b + hi), ((0, 0),) * 4)
            bounds.flat_quad(0, (b + hi, b + top, a + top, a + hi), ((0, 0),) * 4)
            if rail is not None and rail.nearest(np.array([a[[0, 2]], b[[0, 2]]]))[1].min() < RAIL_OPENING * g:
                style = "none"
            else:
                style = styles.get(zone) or (styles.get("bridge") if zone == "ramp" else None) or styles["country"]
            if style != current:
                if spans:
                    self._style(current, spans, side)
                spans = [a]
                current = style
            spans.append(b)
        if spans:
            self._style(current, spans, side)

    def _style(self, style: str, points, side: float) -> None:
        m, mesh, g = self.track.mat, self.barriers, self.g
        if style in WALL_STYLES:
            material, width, base, height, tile = WALL_STYLES[style]
            mesh.wall_run(mesh.slot(m(material)), points, width * g, base * g, height * g, tile * g)
        elif style == "snowbank":
            mesh.bank(mesh.slot(m("Snow")), points, side, np.asarray(SNOWBANK) * g, 3.0 * g)
        elif style != "none":
            parts = RAIL_STYLES.get(style, RAIL_STYLES["fence"])
            for a, b in zip(points, points[1:]):
                self._posts_and_rails(a, b, *parts)

    def _posts_and_rails(self, a, b, post: str, rail: str, heights: tuple, rail_h: float, post_w: float) -> None:
        """A post at a and rails to b, with the heights and widths times Track.size."""
        mesh, m, g = self.barriers, self.track.mat, self.g
        d = (b - a) / max(np.linalg.norm(b - a), 1e-6)
        mesh.beam(mesh.slot(m(post)), a, a + d * post_w * g, post_w * g, -0.2 * g, (max(heights) + rail_h + 0.27) * g, 1.5 * g)
        length = np.linalg.norm(b - a) / (1.5 * g)
        for h in heights:
            lo, hi = np.array([0, h * g, 0]), np.array([0, (h + rail_h) * g, 0])
            mesh.flat_quad(mesh.slot(m(rail)), (a + lo, a + hi, b + hi, b + lo), ((0, 0), (0, 0.1), (length, 0.1), (length, 0)))

    def _bridges(self, road: Road, rings: list) -> None:
        """Deck slabs under the road where it runs on a deck, closed off at the lips of a jump, and piers down to the
        ground."""
        g = self.g
        deck = self.barriers.slot(self.track.mat(self.track.surfaces.get("bridge_deck", "Wall")))
        down = np.array([0, -(RUNOFF_DROP + DECK) * g, 0])
        top = np.array([0, -RUNOFF_DROP * g, 0])
        decked = []
        for a, b in zip(rings[:-1], rings[1:]):
            zone = self.segment_zone(road, a, b)
            if zone not in self.decks:
                continue
            decked.append((a, b))
            wa, wb = a.barrier + 0.25 * g, b.barrier + 0.25 * g
            for side in (-1.0, 1.0):
                pa, pb = a.c + a.r * side * wa, b.c + b.r * side * wb
                length = np.linalg.norm(pb - pa) / (3 * g)
                uvs = ((0, 0), (0, 0.3), (length, 0.3), (length, 0))
                if side > 0:
                    self.barriers.flat_quad(deck, (pa + down, pa + top, pb + top, pb + down), uvs)
                else:
                    self.barriers.flat_quad(deck, (pb + down, pb + top, pa + top, pa + down), uvs)
            if zone not in self.track.open_deck_zones:
                la, ra = a.c - a.r * wa + down, a.c + a.r * wa + down
                lb, rb = b.c - b.r * wb + down, b.c + b.r * wb + down
                self.barriers.flat_quad(deck, (la, ra, rb, lb), ((0, 0), (2, 0), (2, 1), (0, 1)))
        for jump in self.world.jumps:
            if jump.road is not road:
                continue
            for d in (jump.a, jump.b):
                r = self._ring(road, d)
                w = r.barrier + 0.25 * g
                left, right = r.c - r.r * w, r.c + r.r * w
                quad = (left + down, left + np.array([0, 0.02 * g, 0]), right + np.array([0, 0.02 * g, 0]), right + down)
                uvs = ((0, 0), (0, 0.3), (2 * w / (3 * g), 0.3), (2 * w / (3 * g), 0))
                self.barriers.flat_quad(deck, quad, uvs)
                self.barriers.flat_quad(deck, quad[::-1], uvs[::-1])
        self._piers(road, decked)

    def _piers(self, road: Road, decked: list) -> None:
        """Stone pillars or timber trestles under the deck every PIER_SPACING metres where it stands high enough."""
        style = self.track.bridge_piers
        if not style or not decked:
            return
        mesh, m, g = self.barriers, self.track.mat, self.g
        slot = mesh.slot(m("Wall" if style == "stone" else "Wood"))
        size = (1.1 if style == "stone" else 0.32) * g
        for a, b in decked:
            spacing = PIER_SPACING * g
            first = np.ceil(a.d / spacing) * spacing
            for d in np.arange(first, b.d, spacing):
                r = self._ring(road, float(d))
                if r.zone == "gap":
                    continue
                for side in (-1.0, 1.0):
                    p = r.c + r.r * side * (r.barrier - 0.2 * g)
                    y_top = p[1] - (RUNOFF_DROP + DECK) * g
                    y_bottom = float(self.world.height(p[[0, 2]][None])[0]) - 1.0
                    if y_top - y_bottom < 1.2 * g:
                        continue
                    centre = np.array([p[0], (y_top + y_bottom) / 2, p[2]])
                    half = np.array([0, (y_top - y_bottom) / 2, 0])
                    mesh.box(slot, centre, r.r * size / 2, half, np.cross(r.r, [0, 1, 0]) * size / 2, uv_scale=1.5 * g)
                if style == "wood":
                    self._brace(r)

    def _brace(self, r: Ring) -> None:
        """Cross beams between the two trestle posts under the deck."""
        mesh, g = self.barriers, self.g
        slot = mesh.slot(self.track.mat("Wood"))
        y_top = r.c[1] - (RUNOFF_DROP + DECK) * g
        left, right = r.c - r.r * (r.barrier - 0.2 * g), r.c + r.r * (r.barrier - 0.2 * g)
        ground = float(min(self.world.height(left[[0, 2]][None])[0], self.world.height(right[[0, 2]][None])[0]))
        y = y_top - 0.6 * g
        while y - 2.2 * g > ground:
            a = left.copy()
            a[1] = y
            b = right.copy()
            b[1] = y - 2.0 * g
            mesh.beam(slot, a, b, 0.18 * g, -0.09 * g, 0.18 * g, 1.5 * g)
            y -= 2.6 * g

    def _drop(self, jump) -> None:
        """Fall zone at the bottom of a jump's gorge, so a kart that comes up short falls and respawns before the jump,
        and the game sees the gap there. A jump off a ledge onto the road below has none."""
        s, spec = jump.road.spline, jump.spec
        if spec.drop is None:
            return
        c = s.point(jump.centre)
        c[1] = spec.drop
        f = s.tangent(jump.centre)
        right = np.array([f[2], 0.0, -f[0]])
        along = f * (spec.gap / 2 + spec.ramp)
        across = right * spec.width / 2
        corners = (c - along - across, c + along - across, c + along + across, c - along + across)
        mesh = self.col_named("Drop")
        idx = [mesh.vertex(q) for q in corners]
        mesh.quad(0, *idx)
