# myoo-ignore: comments-in-file-header
"""Catmull-Rom centre lines with arc-length lookups and nearest-point queries on the ground plane.

Units are metres in Unity's frame (x east, y up, z north).
"""
import numpy as np


def catmull_rom(control: np.ndarray, closed: bool, step: float = 0.5) -> np.ndarray:
    """Centripetal Catmull-Rom curve through `control` sampled about every `step` metres (on the ground plane)."""
    p = np.asarray(control, float)
    n = len(p)
    out = []
    for i in range(n if closed else n - 1):
        p1, p2 = p[i], p[(i + 1) % n]
        p0 = p[(i - 1) % n] if closed or i > 0 else 2 * p1 - p2
        p3 = p[(i + 2) % n] if closed or i + 2 < n else 2 * p2 - p1

        def knot(t: float, a: np.ndarray, b: np.ndarray) -> float:
            return t + max(np.hypot(*(b - a)[[0, 2]]), 1e-3) ** 0.5

        t0 = 0.0
        t1 = knot(t0, p0, p1)
        t2 = knot(t1, p1, p2)
        t3 = knot(t2, p2, p3)
        steps = max(2, int(np.ceil(np.hypot(*(p2 - p1)[[0, 2]]) / step)))
        t = np.linspace(t1, t2, steps, endpoint=False)[:, None]
        a1 = (t1 - t) / (t1 - t0) * p0 + (t - t0) / (t1 - t0) * p1
        a2 = (t2 - t) / (t2 - t1) * p1 + (t - t1) / (t2 - t1) * p2
        a3 = (t3 - t) / (t3 - t2) * p2 + (t - t2) / (t3 - t2) * p3
        b1 = (t2 - t) / (t2 - t0) * a1 + (t - t0) / (t2 - t0) * a2
        b2 = (t3 - t) / (t3 - t1) * a2 + (t - t1) / (t3 - t1) * a3
        out.append((t2 - t) / (t2 - t1) * b1 + (t - t1) / (t2 - t1) * b2)
    if not closed:
        out.append(p[-1:])
    return np.concatenate(out)


class Spline:
    """Densely sampled curve with arc-length lookups and nearest-point queries on the ground plane."""

    def __init__(self, control, closed: bool):
        self.closed = closed
        self.pts = catmull_rom(np.asarray(control, float), closed)
        seg = np.hypot(*np.diff(self.pts[:, [0, 2]], axis=0).T)
        self.dist = np.concatenate([[0.0], np.cumsum(seg)])
        self.length = self.dist[-1] + (np.hypot(*(self.pts[0] - self.pts[-1])[[0, 2]]) if closed else 0.0)
        if closed:
            self.pts = np.vstack([self.pts, self.pts[:1]])
            self.dist = np.append(self.dist, self.length)

    def wrap(self, d):
        d = np.asarray(d, float)
        return np.mod(d, self.length) if self.closed else np.clip(d, 0.0, self.length)

    def point(self, d) -> np.ndarray:
        d = self.wrap(d)
        return np.stack([np.interp(d, self.dist, self.pts[:, k]) for k in range(3)], axis=-1)

    def tangent(self, d) -> np.ndarray:
        t = self.point(np.asarray(d) + 1.0) - self.point(np.asarray(d) - 1.0)
        t[..., 1] = 0.0
        return t / np.maximum(np.linalg.norm(t, axis=-1, keepdims=True), 1e-9)

    def right(self, d) -> np.ndarray:
        t = self.tangent(d)
        return np.stack([t[..., 2], np.zeros_like(t[..., 0]), -t[..., 0]], axis=-1)

    def curvature(self, d, span: float = 6.0):
        a, b = self.tangent(np.asarray(d) - span), self.tangent(np.asarray(d) + span)
        cross = a[..., 2] * b[..., 0] - a[..., 0] * b[..., 2]
        dot = (a * b).sum(-1)
        return np.arctan2(cross, dot) / (2 * span)

    def nearest(self, xz: np.ndarray, chunk: int = 4096):
        """Distance along the curve and horizontal distance of the closest point, for points (N, 2) as x, z."""
        xz = np.atleast_2d(xz)
        coarse = self.pts[::4, [0, 2]]
        cd = self.dist[::4]
        along = np.empty(len(xz))
        dist = np.empty(len(xz))
        for s in range(0, len(xz), chunk):
            q = xz[s:s + chunk]
            d2 = ((q[:, None, :] - coarse[None, :, :]) ** 2).sum(-1)
            guess = cd[d2.argmin(1)]
            # Refine on the dense samples within 4 m of the guess.
            offs = np.arange(-8, 9) * 0.5
            cand = self.wrap(guess[:, None] + offs[None, :])
            pts = self.point(cand)[..., [0, 2]]
            dd = ((pts - q[:, None, :]) ** 2).sum(-1)
            k = dd.argmin(1)
            along[s:s + chunk] = cand[np.arange(len(q)), k]
            dist[s:s + chunk] = np.sqrt(dd[np.arange(len(q)), k])
        return along, dist
