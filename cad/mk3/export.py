"""Mk3 exports.

The robot mixes CadQuery solids (our parts) with triangle meshes reused from
the reference model, so the whole-robot export is STL.  STEP is written for the
parts that are ours and parametric.

The reused shells are from the Overwatch Snowball Desk Toy by BlackhartFilms
(Thingiverse 3470540), CC BY-NC-SA; anything built on them inherits that licence.
"""
from __future__ import annotations

import os
import struct

import numpy as np
import cadquery as cq
from cadquery import exporters

import cad.mk3.model as V
from cad.mk1.model import Body
from cad.mk3.params import V3 as Q

OUT = "outputs"


def write_stl(bodies, path, tol=0.4, ang=0.25):
    tris = []
    for b in bodies:
        vs, ts = b.shape.tessellate(tol, ang)
        P = np.array([[v.x, v.y, v.z] for v in vs], dtype=np.float32)
        T = np.array(ts, dtype=np.int32)
        if len(T):
            tris.append(P[T])
    tri = np.concatenate(tris).astype(np.float32)
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    with open(path, "wb") as f:
        f.write(b"buoy home mk3".ljust(80, b"\0"))
        f.write(struct.pack("<I", len(tri)))
        rec = np.zeros((len(tri), 50), dtype=np.uint8)
        rec[:, 0:12] = n.astype("<f4").view(np.uint8).reshape(-1, 12)
        rec[:, 12:48] = tri.reshape(len(tri), 9).astype("<f4").view(np.uint8).reshape(-1, 36)
        f.write(rec.tobytes())
    return len(tri)


def printables() -> list[Body]:
    """The parts that are ours: formed, printed or cut for this robot."""
    out = []
    t = Q["visor_t"]
    out.append(Body("mk3_visor_former",
                    V.conformal([(u * 1.10, v * 1.14) for (u, v) in V.VISOR_OUTLINE],
                                -70.0, 0.0), 0.0, "plate", "print",
                    note="male former: drape the foam backing and smoked film over this"))
    out.append(Body("mk3_pixel_backing",
                    V.conformal(V.rounded_rect_pts(
                        Q["matrix_cols"] * Q["matrix_pitch"] + 24,
                        Q["matrix_rows"] * Q["matrix_pitch"] + 24, 16, cv=Q["matrix_v"]),
                        -3.0, 0.8), 0.0, "plate", "print",
                    note="2 mm foam backing the 16 x 7 pixel harness is built on"))
    out += [b for b in V.build_dock3(z_ceiling=0.0) if b.name == "dock_dish"]
    out[-1] = Body("mk3_ceiling_dock", out[-1].shape, 0.0, "plate", "print",
                   note="280 dia ceiling dish")
    return out


def main():
    os.makedirs(f"{OUT}/step", exist_ok=True)
    os.makedirs(f"{OUT}/stl", exist_ok=True)
    bodies = V.build_v3()
    n = write_stl(bodies + V.build_dock3(), f"{OUT}/stl/buoy_home_mk3_robot.stl")
    print(f"wrote buoy_home_mk3_robot.stl  ({n} triangles)")
    for b in printables():
        exporters.export(b.shape, f"{OUT}/step/{b.name}.step")
        exporters.export(b.shape, f"{OUT}/stl/{b.name}.stl", tolerance=0.1, angularTolerance=0.1)
        bb = b.shape.BoundingBox()
        print(f"wrote {b.name:20s} STEP+STL  bbox {bb.xlen:6.1f} x {bb.ylen:6.1f} x {bb.zlen:6.1f} mm")
    open(f"{OUT}/stl/ATTRIBUTION.txt", "w").write(
        "buoy_home_mk3_robot.stl contains shells derived from the Overwatch Snowball\n"
        "Desk Toy by BlackhartFilms (thingiverse.com/thing:3470540), licensed\n"
        "CC BY-NC-SA.  Derivatives inherit that licence: attribution, non-commercial,\n"
        "share-alike.  Snowball is Blizzard Entertainment's character.\n")
    print("wrote ATTRIBUTION.txt")


if __name__ == "__main__":
    main()
