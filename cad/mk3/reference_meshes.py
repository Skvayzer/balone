"""Reference shells, reused from the Snowball desk-toy model.

The outer shapes - head, head cap, side flaps and their linkages, torso and
thruster nacelles - are taken from the printed model instead of being
re-approximated with primitives, then scaled to our size and re-dressed:

    Overwatch Snowball Desk Toy by BlackhartFilms (Thingiverse 3470540),
    CC BY-NC-SA.  Snowball is Blizzard's character - fine for a personal
    prototype, not for anything commercial.

Their model is 44.9 mm in head radius with the front along -Y; ours is
dome_a mm with the front along +X, so every part is rotated 90 degrees about
Z and scaled by dome_a / 44.9.  Their head base plane (z = 0) is already our
origin plane, so Z needs no offset.
"""
from __future__ import annotations

import math
import os
import struct

import numpy as np
from cadquery import Vector as _V   # same vector type the solids use

# The Overwatch Snowball desk-toy STLs (CC BY-NC-SA, not redistributed): unzip the download from
# Printables/Thingiverse ("Overwatch Snowball Desk Toy - 3470540") and point BALONE_REF_DIR at its STLs folder.
REF_DIR = os.environ.get(
    "BALONE_REF_DIR",
    os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
                 "render", "assets", "snowball", "STLs"))
REF_HEAD_R = 44.9          # measured head radius of the printed model


class TriMesh:
    """A raw triangle mesh, rendered and exported alongside the CadQuery solids."""

    def __init__(self, verts, tris):
        self.verts = np.asarray(verts, dtype=np.float64)
        self.tris = np.asarray(tris, dtype=np.int32)

    def tessellate(self, tol=0.0, ang=0.0):        # duck-types a cq.Shape
        return [_V(*p) for p in self.verts], [tuple(t) for t in self.tris]

    def transformed(self, scale=1.0, rot_z=0.0, dx=0.0, dy=0.0, dz=0.0, mirror_y=False):
        v = self.verts * scale
        if mirror_y:
            v = v * np.array([1.0, -1.0, 1.0])
        a = math.radians(rot_z)
        c, s = math.cos(a), math.sin(a)
        x = v[:, 0] * c - v[:, 1] * s
        y = v[:, 0] * s + v[:, 1] * c
        out = np.stack([x + dx, y + dy, v[:, 2] + dz], axis=1)
        t = self.tris[:, ::-1] if mirror_y else self.tris
        return TriMesh(out, t)

    def bbox(self):
        return self.verts.min(0), self.verts.max(0)

    def Volume(self):
        """Signed volume of the closed mesh (divergence theorem)."""
        a, b, c = (self.verts[self.tris[:, i]] for i in range(3))
        return float(abs(np.einsum("ij,ij->i", a, np.cross(b, c)).sum()) / 6.0)

    def Center(self):
        """Area-weighted centroid - good enough for the mass bookkeeping."""
        a, b, c = (self.verts[self.tris[:, i]] for i in range(3))
        w = np.linalg.norm(np.cross(b - a, c - a), axis=1)[:, None]
        return _V(*(((a + b + c) / 3.0 * w).sum(0) / max(w.sum(), 1e-9)))

    def BoundingBox(self):
        lo, hi = self.bbox()
        return _BB(lo, hi)


class _BB:
    def __init__(self, lo, hi):
        self.xmin, self.ymin, self.zmin = lo
        self.xmax, self.ymax, self.zmax = hi
        self.xlen, self.ylen, self.zlen = hi - lo


def read_stl(path: str) -> TriMesh:
    with open(path, "rb") as f:
        head = f.read(84)
        n = struct.unpack("<I", head[80:84])[0]
        data = f.read(n * 50)
    if len(data) < n * 50:                                  # ASCII fallback
        tok = open(path).read().split()
        pts = [float(x) for i, x in enumerate(tok) if tok[i - 1] == "vertex"]
        v = np.array(pts).reshape(-1, 3)
    else:
        a = np.frombuffer(data, dtype=np.uint8).reshape(n, 50)
        v = a[:, 12:48].copy().view("<f4").reshape(n * 3, 3).astype(np.float64)
    # weld duplicate vertices so the renderer can smooth across them
    key = np.round(v * 1e4).astype(np.int64)
    _, idx, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    return TriMesh(v[idx], inv.ravel().reshape(-1, 3))


_CACHE: dict[str, TriMesh] = {}


def load(rel: str) -> TriMesh:
    if rel not in _CACHE:
        _CACHE[rel] = read_stl(os.path.join(REF_DIR, rel))
    return _CACHE[rel]


def available() -> bool:
    return os.path.isdir(REF_DIR)


def part(rel: str, head_r: float, rot_z: float = 90.0, mirror_y: bool = False) -> TriMesh:
    """Load a reference part, scaled to our head radius and turned to face +X."""
    return load(rel).transformed(scale=head_r / REF_HEAD_R, rot_z=rot_z, mirror_y=mirror_y)
