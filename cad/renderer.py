"""A small software renderer for the Balone model.

Deferred shading over a z-buffered rasteriser: enough control to get the soft
balloon skin, the dark visor and the glowing cyan face without a GPU.
"""
from __future__ import annotations

import math
import os
import time

import numpy as np
from PIL import Image

import cad.mk1.model as M
from cad.mk1.model import MATS, Body

OUT = "outputs/renders"


# --------------------------------------------------------------------------
# meshing
# --------------------------------------------------------------------------
class Mesh:
    def __init__(self):
        self.pos = []       # (n,3)
        self.nrm = []
        self.tri = []
        self.mat = []       # per triangle
        self.n = 0
        self.mats: list[str] = []

    def mat_id(self, name: str) -> int:
        if name not in self.mats:
            self.mats.append(name)
        return self.mats.index(name)

    def add_body(self, b: Body, tol=0.08, ang=0.12, smooth=40.0):
        vs, ts = b.shape.tessellate(tol, ang)
        if not ts:
            return
        V = np.array([[v.x, v.y, v.z] for v in vs], dtype=np.float64)
        T = np.array(ts, dtype=np.int32)
        # face normals
        e1 = V[T[:, 1]] - V[T[:, 0]]
        e2 = V[T[:, 2]] - V[T[:, 0]]
        fn = np.cross(e1, e2)
        ln = np.linalg.norm(fn, axis=1, keepdims=True)
        fn = fn / np.maximum(ln, 1e-12)
        # area-weighted vertex normals.  OCC duplicates vertices along surface
        # seams, so weld by position first or the seam shows as a lighting crease.
        key = np.round(V * 1e3).astype(np.int64)
        _, inv = np.unique(key, axis=0, return_inverse=True)
        inv = inv.ravel()
        acc = np.zeros((inv.max() + 1, 3))
        w = ln  # 2*area
        for k in range(3):
            np.add.at(acc, inv[T[:, k]], fn * w)
        vn = acc[inv]
        nl = np.linalg.norm(vn, axis=1, keepdims=True)
        vn = vn / np.maximum(nl, 1e-12)
        cos_lim = math.cos(math.radians(smooth))
        out_n = np.empty((T.shape[0], 3, 3))
        for k in range(3):
            cand = vn[T[:, k]]
            keep = (np.sum(cand * fn, axis=1) > cos_lim)[:, None]
            out_n[:, k, :] = np.where(keep, cand, fn)
        base = self.n
        self.pos.append(V[T].reshape(-1, 3))
        self.nrm.append(out_n.reshape(-1, 3))
        self.tri.append(np.arange(base, base + 3 * T.shape[0]).reshape(-1, 3))
        self.mat.append(np.full(T.shape[0], self.mat_id(b.mat), dtype=np.int32))
        self.n += 3 * T.shape[0]

    def finish(self):
        self.pos = np.concatenate(self.pos).astype(np.float32)
        self.nrm = np.concatenate(self.nrm).astype(np.float32)
        self.tri = np.concatenate(self.tri)
        self.mat = np.concatenate(self.mat)
        return self


def build_mesh(bodies, tol=0.08):
    m = Mesh()
    for b in bodies:
        try:
            m.add_body(b, tol=tol)
        except Exception as e:
            print(f"   ! mesh failed for {b.name}: {e}")
    return m.finish()


# --------------------------------------------------------------------------
# camera
# --------------------------------------------------------------------------
class Cam:
    def __init__(self, eye, target, up=(0, 0, 1), fov=32.0):
        self.eye = np.array(eye, dtype=np.float64)
        f = np.array(target, dtype=np.float64) - self.eye
        f /= np.linalg.norm(f)
        r = np.cross(f, np.array(up, dtype=np.float64))
        r /= np.linalg.norm(r)
        u = np.cross(r, f)
        self.basis = np.stack([r, u, f])        # rows
        self.fov = fov


def orbit(az_deg, el_deg, dist, target=(0, 0, -60), fov=32.0):
    az, el = math.radians(az_deg), math.radians(el_deg)
    t = np.array(target, dtype=np.float64)
    eye = t + dist * np.array([math.cos(el) * math.cos(az),
                               math.cos(el) * math.sin(az),
                               math.sin(el)])
    return Cam(eye, t, fov=fov)


# --------------------------------------------------------------------------
# rasteriser
# --------------------------------------------------------------------------
def raster(mesh, cam, W, H, mats_rgba, transparent_pass=False, gbuf=None):
    view = (mesh.pos - cam.eye.astype(np.float32)) @ cam.basis.T.astype(np.float32)
    fy = (H / 2) / math.tan(math.radians(cam.fov) / 2)
    z = view[:, 2]
    safe = np.maximum(z, 1e-3)
    sx = W / 2 + view[:, 0] * fy / safe
    sy = H / 2 - view[:, 1] * fy / safe

    tri = mesh.tri
    X = sx[tri]
    Y = sy[tri]
    Z = z[tri]
    alpha = mats_rgba[mesh.mat, 3]
    want = (alpha < 0.999) if transparent_pass else (alpha >= 0.999)
    keep = want & (Z.min(axis=1) > 1.0)
    if transparent_pass:
        # one blend per surface: drop the back faces of the thin films
        c = mesh.pos[tri].mean(axis=1)
        nn = mesh.nrm[tri].mean(axis=1)
        keep &= np.sum(nn * (cam.eye.astype(np.float32)[None, :] - c), axis=1) > 0
    # screen-space bbox cull
    keep &= (X.max(axis=1) >= 0) & (X.min(axis=1) < W) & (Y.max(axis=1) >= 0) & (Y.min(axis=1) < H)
    idx = np.nonzero(keep)[0]
    if transparent_pass:
        order = np.argsort(-Z[idx].mean(axis=1))      # back to front
        idx = idx[order]

    depth, nrm_b, pos_b, mat_b, col_b = gbuf
    for t in idx:
        x0, x1, x2 = X[t]
        y0, y1, y2 = Y[t]
        z0, z1, z2 = Z[t]
        bx0 = max(int(math.floor(min(x0, x1, x2))), 0)
        bx1 = min(int(math.ceil(max(x0, x1, x2))) + 1, W)
        by0 = max(int(math.floor(min(y0, y1, y2))), 0)
        by1 = min(int(math.ceil(max(y0, y1, y2))) + 1, H)
        if bx1 <= bx0 or by1 <= by0:
            continue
        area = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
        if abs(area) < 1e-9:
            continue
        xs = np.arange(bx0, bx1, dtype=np.float32) + 0.5
        ys = np.arange(by0, by1, dtype=np.float32)[:, None] + 0.5
        w0 = ((x1 - xs) * (y2 - ys) - (x2 - xs) * (y1 - ys)) / area
        w1 = ((x2 - xs) * (y0 - ys) - (x0 - xs) * (y2 - ys)) / area
        w2 = 1.0 - w0 - w1
        m = (w0 >= 0) & (w1 >= 0) & (w2 >= 0)
        if not m.any():
            continue
        iz = w0 / z0 + w1 / z1 + w2 / z2
        zz = 1.0 / np.where(iz == 0, 1e-9, iz)
        sub = depth[by0:by1, bx0:bx1]
        m &= zz < sub
        if not m.any():
            continue
        c0 = (w0 / z0 * zz)[m]
        c1 = (w1 / z1 * zz)[m]
        c2 = (w2 / z2 * zz)[m]
        v = mesh.tri[t]
        n = (mesh.nrm[v[0]] * c0[:, None] + mesh.nrm[v[1]] * c1[:, None] + mesh.nrm[v[2]] * c2[:, None])
        p = (mesh.pos[v[0]] * c0[:, None] + mesh.pos[v[1]] * c1[:, None] + mesh.pos[v[2]] * c2[:, None])
        if transparent_pass:
            yield (by0, by1, bx0, bx1, m, zz[m], n, p, mesh.mat[t])
        else:
            sub[m] = zz[m]
            nrm_b[by0:by1, bx0:bx1][m] = n
            pos_b[by0:by1, bx0:bx1][m] = p
            mat_b[by0:by1, bx0:bx1][m] = mesh.mat[t]
    return


# --------------------------------------------------------------------------
# shading
# --------------------------------------------------------------------------
LIGHTS = [
    # direction (towards the light), colour, intensity
    ((0.55, 0.62, 0.56), (1.00, 0.97, 0.92), 1.15),     # key, upper front-left
    ((-0.70, -0.35, 0.25), (0.55, 0.72, 1.00), 0.55),   # cool fill from behind right
    ((-0.30, 0.55, -0.55), (0.45, 0.60, 0.85), 0.30),   # bounce from below
]
SKY = np.array([0.30, 0.42, 0.58])
GND = np.array([0.07, 0.09, 0.13])


def shade(n, p, matid, mats, eye, lights=None):
    n = n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9)
    v = eye[None, :] - p
    v = v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
    n = np.where(np.sum(n * v, axis=-1, keepdims=True) < 0, -n, n)      # two sided

    albedo = mats["color"][matid]
    rough = mats["rough"][matid][:, None]
    metal = mats["metal"][matid][:, None]
    emis = mats["emis"][matid]

    up = n[:, 2:3]
    amb = GND[None, :] + (SKY - GND)[None, :] * (0.5 + 0.5 * up)
    col = albedo * amb * 0.55

    shin = 2.0 / np.maximum(rough, 0.05) ** 2
    spec_tint = 0.045 * (1 - metal) + albedo * metal
    for ldir, lcol, inten in (lights or LIGHTS):
        L = np.array(ldir, dtype=np.float32)
        L = L / np.linalg.norm(L)
        lc = np.array(lcol, dtype=np.float32) * inten
        ndl = np.maximum(np.sum(n * L[None, :], axis=-1, keepdims=True), 0.0)
        col = col + albedo * ndl * lc[None, :]
        h = L[None, :] + v
        h = h / np.maximum(np.linalg.norm(h, axis=-1, keepdims=True), 1e-9)
        ndh = np.maximum(np.sum(n * h, axis=-1, keepdims=True), 0.0)
        col = col + spec_tint * (ndh ** shin) * lc[None, :] * (1.0 - 0.5 * rough)

    # soft fresnel rim - what makes the skin read as a balloon
    ndv = np.clip(np.sum(n * v, axis=-1, keepdims=True), 0, 1)
    rim = (1.0 - ndv) ** 3.5
    lit = np.clip(emis.max(axis=-1, keepdims=True), 0, 1)        # no rim on glowing parts
    col = col + rim * np.array([0.35, 0.52, 0.80])[None, :] * (1.0 - metal) * 0.75 * (1 - lit)
    col = col * (1 - lit * 0.6) + emis * 1.55
    return col


def material_arrays(names):
    n = len(names)
    out = {"color": np.zeros((n, 3), np.float32), "rough": np.zeros(n, np.float32),
           "metal": np.zeros(n, np.float32), "alpha": np.ones(n, np.float32),
           "emis": np.zeros((n, 3), np.float32)}
    for i, k in enumerate(names):
        m = MATS[k]
        out["color"][i] = m.color
        out["rough"][i] = m.rough
        out["metal"][i] = m.metal
        out["alpha"][i] = m.alpha
        if m.emissive:
            out["emis"][i] = m.emissive
    return out


def background(W, H, cam, bg=None):
    ys = np.linspace(0, 1, H)[:, None]
    xs = np.linspace(-1, 1, W)[None, :]
    g = np.clip(1.0 - np.sqrt(xs ** 2 + (ys * 2 - 1.15) ** 2) * 0.62, 0, 1)
    top, glow = bg if bg is not None else (np.array([0.028, 0.045, 0.078]),
                                           np.array([0.075, 0.145, 0.235]))
    img = top[None, None, :] + (glow - top)[None, None, :] * (g ** 2.0)[:, :, None]
    return img.astype(np.float32)


def blur(img, r):
    out = img
    k = np.ones(2 * r + 1, np.float32) / (2 * r + 1)
    for ax in (0, 1):
        out = np.apply_along_axis(lambda m: np.convolve(m, k, mode="same"), ax, out)
    return out


def box_blur(img, r, passes=2):
    out = img.copy()
    for _ in range(passes):
        c = np.cumsum(np.pad(out, ((r + 1, r), (0, 0), (0, 0)), mode="edge"), axis=0)
        out = (c[2 * r + 1:] - c[:-(2 * r + 1)]) / (2 * r + 1)
        c = np.cumsum(np.pad(out, ((0, 0), (r + 1, r), (0, 0)), mode="edge"), axis=1)
        out = (c[:, 2 * r + 1:] - c[:, :-(2 * r + 1)]) / (2 * r + 1)
    return out


def render(bodies, cam, W=1500, H=1125, ss=2, tol=0.08, mesh=None, lights=None, bg=None):
    t0 = time.time()
    w, h = W * ss, H * ss
    mesh = mesh if mesh is not None else build_mesh(bodies, tol)
    mats = material_arrays(mesh.mats)
    rgba = np.concatenate([mats["color"], mats["alpha"][:, None]], axis=1)

    depth = np.full((h, w), np.inf, np.float32)
    nrm_b = np.zeros((h, w, 3), np.float32)
    pos_b = np.zeros((h, w, 3), np.float32)
    mat_b = np.full((h, w), -1, np.int32)
    gbuf = (depth, nrm_b, pos_b, mat_b, None)

    for _ in raster(mesh, cam, w, h, rgba, False, gbuf):
        pass

    img = background(w, h, cam, bg)
    hit = mat_b >= 0
    if hit.any():
        col = shade(nrm_b[hit], pos_b[hit], mat_b[hit], mats, cam.eye.astype(np.float32), lights)
        img[hit] = col
    emis_img = np.zeros((h, w, 3), np.float32)
    e = mats["emis"][np.maximum(mat_b, 0)] * hit[:, :, None]
    emis_img += e * img

    # transparent pass, back to front
    for (by0, by1, bx0, bx1, m, zz, n, p, mid) in raster(mesh, cam, w, h, rgba, True, gbuf):
        a = float(mats["alpha"][mid])
        col = shade(n, p, np.full(n.shape[0], mid), mats, cam.eye.astype(np.float32), lights)
        tile = img[by0:by1, bx0:bx1]
        tile[m] = tile[m] * (1 - a) + col * a
        if mats["emis"][mid].any():
            et = emis_img[by0:by1, bx0:bx1]
            et[m] = np.maximum(et[m], col * mats["emis"][mid] * a)

    # bloom
    bl = box_blur(emis_img, max(2, int(0.005 * w)), 2) * 1.6
    bl += box_blur(emis_img, max(6, int(0.022 * w)), 2) * 1.25
    img = img + bl

    # tone map + gamma, then downsample
    img = img / (1.0 + img * 0.55)
    img = np.clip(img, 0, 1) ** (1 / 2.2)
    img = img.reshape(H, ss, W, ss, 3).mean(axis=(1, 3))
    print(f"    rendered in {time.time()-t0:.1f}s")
    return (img * 255 + 0.5).astype(np.uint8)


def save(img, name):
    os.makedirs(OUT, exist_ok=True)
    Image.fromarray(img).save(f"{OUT}/{name}.png")
    print(f"    wrote {OUT}/{name}.png")


if __name__ == "__main__":
    bodies = M.build_robot()
    mesh = build_mesh(bodies)
    print(f"  mesh: {mesh.tri.shape[0]} triangles")
    import sys
    if "--face" in sys.argv:
        img = render(bodies, orbit(8, 6, 620, (288, 0, 20), fov=34), mesh=mesh)
        save(img, "test_face")
    else:
        img = render(bodies, orbit(38, 10, 1700, (0, 0, -70)), mesh=mesh)
        save(img, "test_threequarter")
