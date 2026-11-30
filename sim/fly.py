"""Phase 3 - fly the Mk4 in MuJoCo and test the control layout.

Scenario, one continuous flight:
  hover -> climb 1 m -> fly 2 m forward -> 1 m sideways -> yaw 90 deg ->
  hold in a 0.4 m/s gust -> motors off, drift up and park under the ceiling.
Controller: outer position/yaw PID in the world frame, allocated to the four
thrusters with the pseudo-inverse of the layout matrix (L5 from Phase 1), with
joint saturation of the horizontal + yaw demand.  Uses true state; sensor
noise is a Phase-3b item once the IMU is chosen.
Writes docs/reports/03_flight.png and docs/reports/03_flight_log.md.
"""
from __future__ import annotations

import math
import os

import mujoco
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "docs", "reports")
G = 9.81
gf = lambda n: n * 1000 / G

import json
SIM = os.environ.get("BALONE_SIM", "mk4")
CFG = (json.load(open(os.path.join(HERE, "mk5.json"))) if SIM == "mk5"
       else dict(name="Mk4", xml="mk4.xml", V_ENV=0.2086, com_depth=0.210, head_r=0.390))
SUF = "" if SIM == "mk4" else f"_{SIM}"
model = mujoco.MjModel.from_xml_path(os.path.join(HERE, CFG["xml"]))
data = mujoco.MjData(model)
hull = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_BODY, "hull")
cb_site = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_SITE, "cb")
dt = model.opt.timestep

# Masses: the hull body carries the DRY robot (173.9 g), the trim ballast (21.3 g at
# 0.95 g/L effective lift) and the gas inside the envelope (53.0 g) - everything that
# is accelerated with it.  Buoyancy is the true displaced-air force rho_air*V*g at the
# centre of buoyancy.  Added mass is emulated by the welded "vmass" body
# (0.5*rho_air*V = 125.6 g) whose own weight is cancelled every step, so it adds
# translational inertia only (potential-flow sphere estimate; direction dependence
# and the gas's own distribution are neglected).
RHO_AIR, V_ENV = 1.204, CFG["V_ENV"]
vmass = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_BODY, "vmass")
M_VIRT = float(model.body_mass[vmass])
MASS = float(model.body_subtreemass[hull]) - M_VIRT
BALONE = RHO_AIR * V_ENV * G

# layout matrix in the body frame (force x,y,z and yaw torque), same as Phase 1
def layout_B():
    cols = []
    for name in ("t0", "t1", "t2", "t3"):
        sid = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_SITE, name)
        p = model.site_pos[sid].copy()
        q = model.site_quat[sid]
        R = np.zeros(9); mujoco.mju_quat2Mat(R, q)
        d = R.reshape(3, 3)[:, 2]
        cols.append([d[0], d[1], d[2], np.cross(p - model.body_ipos[hull], d)[2]])
    return np.array(cols).T
B = layout_B()
B_pinv = np.linalg.pinv(B)
VERT_UP = B[2, 3] > 0            # Mk5: the vertical prop's efficient direction pushes the robot UP
VERT_WORD = "up" if VERT_UP else "down"
U_MAX = np.array([0.06, 0.06, 0.06, 0.07])      # N, in the efficient direction
REV_EFF = 0.65                                   # [E] unmeasured reverse thrust ratio


def allocate(wrench):
    """Delivered thrust in N; preserve ring wrench direction on saturation."""
    u = B_pinv @ np.asarray(wrench)
    lim = np.where(u >= 0, U_MAX, U_MAX * REV_EFF)
    u[:3] /= max(1.0, np.max(np.abs(u[:3]) / lim[:3]))
    u[3] = np.clip(u[3], -U_MAX[3] * REV_EFF, U_MAX[3])
    return u

# Historical gains for this dry-mass demo, not retuned for gas/fluid inertia. The
# vertical channel feeds forward the known +3 g buoyancy bias and integrates
# the rest (thermal drift, helium loss); the horizontal channel integrates the
# steady part of a draft.
KP_XY, KD_XY, KI_XY = 0.14, 0.36, 0.035
KP_Z, KD_Z, KI_Z = 0.40, 0.65, 0.06
KP_YAW, KD_YAW = 0.012, 0.010      # N m per rad, per rad/s
F_H_MAX, F_Z_MAX, M_MAX = 0.059, 0.06, 0.012   # 6 gf horizontal peak = motor rating
FF_Z = -(BALONE - MASS * G)          # cancel the net buoyancy bias (+3 g by design)
_int = np.zeros(3)
_Fw_f = np.zeros(3)                # first-order command filter; not a slew-rate bound
_ref_f = None                      # ramped position reference
V_H_MAX, V_Z_MAX = 0.30, 0.20      # m/s: how fast the reference is allowed to move
mujoco.mj_forward(model, data)     # so xipos/cvel are valid on the first call


def yaw_of(q):
    w, x, y, z = q
    return math.atan2(2 * (w * z + x * y), 1 - 2 * (y * y + z * z))


def tilt_of(q):
    """Angle between the hull's z axis and vertical, degrees."""
    w, x, y, z = q
    zz = 1 - 2 * (x * x + y * y)
    return math.degrees(math.acos(max(-1.0, min(1.0, zz))))


def apply_buoyancy():
    cb = data.site_xpos[cb_site]
    com = data.xipos[hull]
    F = np.array([0, 0, BALONE])
    data.xfrc_applied[hull, :3] = F
    data.xfrc_applied[hull, 3:] = np.cross(cb - com, F)
    data.xfrc_applied[vmass, :3] = np.array([0, 0, M_VIRT * G])   # cancel the virtual mass's weight
    data.xfrc_applied[vmass, :3] = np.array([0, 0, M_VIRT * G])   # cancel the virtual mass's weight


def controller(p_ref, yaw_ref, motors_on=True):
    p = data.xipos[hull].copy()
    # cvel is based at the subtree COM, not necessarily this inertial frame.
    jp = np.zeros((3, model.nv))
    mujoco.mj_jacBodyCom(model, data, jp, None, hull)
    v = jp @ data.qvel
    q = data.xquat[hull]
    yaw = yaw_of(q)
    yaw_rate = data.cvel[hull][2]
    if not motors_on:
        data.ctrl[:] = 0.0
        return np.zeros(4), p, yaw
    global _ref_f
    if _ref_f is None:
        _ref_f = p.copy()
    d = p_ref - _ref_f
    h = np.hypot(d[0], d[1])
    if h > V_H_MAX * dt:
        d[:2] *= V_H_MAX * dt / h
    d[2] = max(-V_Z_MAX * dt, min(V_Z_MAX * dt, d[2]))
    _ref_f += d
    e = _ref_f - p
    # conditional integration: hold the integrator while the axis is saturated
    sat = np.abs(_Fw_f) > 0.95 * np.array([F_H_MAX, F_H_MAX, F_Z_MAX])
    _int[:] = np.where(sat, _int, np.clip(_int + e * dt, -0.4, 0.4))
    Fw = np.array([KP_XY * e[0] - KD_XY * v[0] + KI_XY * _int[0],
                   KP_XY * e[1] - KD_XY * v[1] + KI_XY * _int[1],
                   KP_Z * e[2] - KD_Z * v[2] + KI_Z * _int[2] + FF_Z])
    h = np.hypot(Fw[0], Fw[1])
    if h > F_H_MAX:
        Fw[:2] *= F_H_MAX / h
    Fw[2] = max(-F_Z_MAX, min(F_Z_MAX, Fw[2]))
    _Fw_f[:] += (Fw - _Fw_f) * min(1.0, dt / 0.35)           # 0.35 s first-order filter
    Fw = _Fw_f.copy()
    eyaw = (yaw_ref - yaw + math.pi) % (2 * math.pi) - math.pi
    Mz = max(-M_MAX, min(M_MAX, KP_YAW * eyaw - KD_YAW * yaw_rate))
    c, s = math.cos(yaw), math.sin(yaw)
    Fb = np.array([c * Fw[0] + s * Fw[1], -s * Fw[0] + c * Fw[1], Fw[2]])
    u = allocate([Fb[0], Fb[1], Fb[2], Mz])
    # MuJoCo site controls are forces, not ESC throttle. Reverse is represented
    # by the asymmetric force bounds; no motor/ESC dynamics are simulated.
    data.ctrl[:] = u
    return u, p, yaw


# ---------------- scenario ----------------
Z0 = 1.30 - CFG["com_depth"]      # references are for the centre of mass
PHASES = [
    (0, 6,   "hover",            lambda t: (np.array([0, 0, Z0]), 0.0)),
    (6, 20,  "climb 1 m",        lambda t: (np.array([0, 0, Z0 + 1.0]), 0.0)),
    (20, 34, "descend 1.2 m",    lambda t: (np.array([0, 0, Z0 - 0.2]), 0.0)),
    (34, 56, "forward 2 m",      lambda t: (np.array([2.0, 0, Z0 - 0.2]), 0.0)),
    (56, 72, "sideways 1 m",     lambda t: (np.array([2.0, 1.0, Z0 - 0.2]), 0.0)),
    (72, 84, "yaw 90 deg",       lambda t: (np.array([2.0, 1.0, Z0 - 0.2]), math.pi / 2)),
    (84, 104, "hold in 0.4 m/s gust", lambda t: (np.array([2.0, 1.0, Z0 - 0.2]), math.pi / 2)),
    (104, 126, "fly to the dock approach point", lambda t: (np.array([2.0, 0.0, 1.70]), 0.0)),
    (126, 152, "motors off: drift up into the dock", None),
]
GUST = (86.0, 98.0, np.array([-0.4, 0.15, 0.0]))

def run(frame_cb=None, frame_every=0):
    """Run the scenario.  frame_cb(t, phase_name, p_ref, u, wind) is called every
    `frame_every` steps (for recording)."""
    global log, events
    log = {k: [] for k in ("t", "x", "y", "z", "yaw", "tilt", "u0", "u1", "u2", "u3",
                           "xr", "yr", "zr", "yawr", "wind")}
    events = []
    mujoco.mj_resetData(model, data)
    data.qpos[2] = 1.30
    mujoco.mj_forward(model, data)
    global _ref_f
    _int[:] = 0; _Fw_f[:] = 0; _ref_f = None
    n = int(T_END / dt)
    phase_i = 0
    for k in range(n):
        t = k * dt
        while phase_i < len(PHASES) - 1 and t >= PHASES[phase_i][1]:
            phase_i += 1
            events.append((t, PHASES[phase_i][2]))
        t0, t1, name, ref = PHASES[phase_i]
        model.opt.wind[:] = GUST[2] if GUST[0] <= t < GUST[1] else 0.0
        apply_buoyancy()
        if ref is None:
            u, p, yaw = controller(None, None, motors_on=False)
            p_ref, yaw_ref = np.array([np.nan] * 3), np.nan
        else:
            p_ref, yaw_ref = ref(t)
            u, p, yaw = controller(p_ref, yaw_ref)
        mujoco.mj_step(model, data)
        if k % 25 == 0:
            log["t"].append(t)
            log["x"].append(p[0]); log["y"].append(p[1]); log["z"].append(p[2])
            log["yaw"].append(math.degrees(yaw)); log["tilt"].append(tilt_of(data.xquat[hull]))
            for i in range(4):
                log[f"u{i}"].append(gf(u[i]))
            log["xr"].append(p_ref[0]); log["yr"].append(p_ref[1]); log["zr"].append(p_ref[2])
            log["yawr"].append(math.degrees(yaw_ref) if not np.isnan(yaw_ref) else np.nan)
            log["wind"].append(np.linalg.norm(model.opt.wind))
        if frame_cb is not None and frame_every and k % frame_every == 0:
            frame_cb(t, name, p_ref, yaw_ref, u, model.opt.wind.copy())
    return {k: np.array(v) for k, v in log.items()}


T_END = PHASES[-1][1]

def report(L):
    # ---------------- metrics ----------------
    def settle_time(t, x, xr, t_start, tol, t_end=None):
        m = (t >= t_start) & (t < (t_end if t_end else t_start + 1e9))
        tt, xx, rr = t[m], x[m], xr[m]
        err = np.abs(xx - rr)
        ok = err < tol
        for i in range(len(ok)):
            if ok[i:].all():
                return f"{tt[i] - t_start:.1f} s"
        unit = "cm" if tol < 1 else "deg"
        return f"not held; final error {err[-1]*(100 if tol < 1 else 1):.0f} {unit}"

    md = [f"# Flight test in MuJoCo ({CFG['name']}, layout L5)\n",
          f"_Phase 3. `sim/fly.py` on `sim/{CFG['xml']}`. Ideal-state, dry-mass demo: "
          "ellipsoid drag and velocity-dependent fluid terms, but no acceleration added "
          "inertia or enclosed-gas inertia. Buoyancy is applied at CB each step. "
          "Four ideal force actuators, about 6.1 gf ring / 7.1 gf vertical forward limits, PID + pseudo-inverse "
          "allocation._\n",
          "| manoeuvre | result |\n|---|---|"]
    md.append(f"| climb 1 m | within 5 cm: {settle_time(L['t'], L['z'], L['zr'], 6, 0.05, 20)} |")
    dsc = (L['t'] >= 20) & (L['t'] < 34)
    vz = np.gradient(L['z'][dsc], L['t'][dsc])
    u3_down = -L['u3'][dsc] if VERT_UP else L['u3'][dsc]
    md.append(f"| descend 1.2 m | within 5 cm: {settle_time(L['t'], L['z'], L['zr'], 20, 0.05, 34)}; "
              f"peak descent rate {-vz.min():.2f} m/s with the vertical prop at "
              f"{np.max(u3_down):.1f} gf down{' (its derated reverse)' if VERT_UP else ''} |")
    md.append(f"| forward 2 m | within 10 cm: {settle_time(L['t'], L['x'], L['xr'], 34, 0.10, 56)} |")
    md.append(f"| sideways 1 m | within 10 cm: {settle_time(L['t'], L['y'], L['yr'], 56, 0.10, 72)} |")
    md.append(f"| yaw 90 deg | within 5 deg: {settle_time(L['t'], L['yaw'], L['yawr'], 72, 5.0, 84)} |")
    g = (L["t"] >= GUST[0]) & (L["t"] < GUST[1])
    md.append(f"| 0.4 m/s gust for 12 s | max position error "
              f"{np.nanmax(np.hypot(L['x'][g]-L['xr'][g], L['y'][g]-L['yr'][g]))*100:.0f} cm, "
              f"ring thrust peaked at {np.max(np.abs(np.stack([L['u0'][g],L['u1'][g],L['u2'][g]]))):.1f} gf |")
    md.append(f"| pendulum | hull tilt never exceeded {np.nanmax(L['tilt']):.1f} deg |")
    off = L["t"] >= 126
    i0 = int(np.argmax(off))
    md.append(f"| dock approach | at motors-off the robot was {np.hypot(L['x'][i0]-2.0, L['y'][i0]):.2f} m "
              f"from the dock axis (dish radius 75 mm) and rose {L['z'][off][-1]-L['z'][i0]:.2f} m into it |")
    md.append(f"| motors off | drifted up {L['z'][off][-1]-L['z'][off][0]:.2f} m in 26 s on +3 g buoyancy "
              f"toward the ceiling (head top {L['z'][off][-1]+CFG['com_depth']+CFG['head_r']:.2f} m, ceiling 2.68); "
              "no capture, magnet, contacts or charging model |")
    md.append("")
    if VERT_UP:
        md.append("In this model, +3 g trim makes the unpowered robot rise toward the ceiling; "
                  "dock acquisition is not modelled. The vertical prop sits in the bay's central bore and "
                  "blows DOWN (an upward jet would hit the dish film), so its efficient direction pushes the "
                  f"robot UP; holding altitude and descending use its derated reverse ({REV_EFF*100:.0f} %), "
                  "of which 3 gf go to cancelling the trim lift. Trimming closer to neutral buys descent rate.\n")
    else:
        md.append("In this model, +3 g trim makes the unpowered robot rise toward the ceiling; "
                  "dock acquisition is not modelled. Holding altitude already takes 3 gf of *downward* thrust "
                  "from the vertical prop, and descending takes more, so the vertical prop is mounted "
                  "with its efficient (cambered) direction pushing DOWN; climbing uses its weaker "
                  f"reverse ({REV_EFF*100:.0f} %) plus the free 3 g of buoyancy.\n")
    gust_error = np.nanmax(np.hypot(L['x'][g]-L['xr'][g], L['y'][g]-L['yr'][g]))
    md.append(f"Gust position gate (0.30 m): **{'PASS' if gust_error <= 0.30 else 'FAIL'}** "
              f"({gust_error:.2f} m maximum error). This is a controllability demonstration, "
              "not a validated physical flight or docking test.\n")
    md.append("What this sim does not yet include: sensor noise and latency (IMU/ToF/camera), motor "
              "spin-up lag (~50 ms), prop reversal dead-band, and envelope flexing. None of them "
              "have been shown harmless; validate their effects before flight.\n")
    open(os.path.join(OUT, f"03_flight_log{SUF}.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))

    # ---------------- plot ----------------
    fig, ax = plt.subplots(4, 1, figsize=(11, 11), sharex=True)
    ax[0].plot(L["t"], L["x"], label="x"); ax[0].plot(L["t"], L["xr"], "--", color="C0", alpha=.5)
    ax[0].plot(L["t"], L["y"], label="y"); ax[0].plot(L["t"], L["yr"], "--", color="C1", alpha=.5)
    ax[0].plot(L["t"], L["z"], label="z"); ax[0].plot(L["t"], L["zr"], "--", color="C2", alpha=.5)
    ax[0].set_ylabel("position, m"); ax[0].legend(loc="upper left"); ax[0].grid(alpha=.3)
    ax[1].plot(L["t"], L["yaw"], label="yaw"); ax[1].plot(L["t"], L["yawr"], "--", alpha=.5)
    ax[1].plot(L["t"], L["tilt"], label="hull tilt"); ax[1].set_ylabel("deg"); ax[1].legend(); ax[1].grid(alpha=.3)
    for i, nm in enumerate(("ring 0 (front)", "ring 1", "ring 2", "vertical")):
        ax[2].plot(L["t"], L[f"u{i}"], label=nm, lw=1)
    ax[2].set_ylabel("thrust, gf"); ax[2].legend(ncol=4, fontsize=8); ax[2].grid(alpha=.3)
    ax[3].plot(L["t"], L["wind"], color="k"); ax[3].set_ylabel("wind, m/s"); ax[3].set_xlabel("time, s"); ax[3].grid(alpha=.3)
    for t_ev, name in events:
        for a in ax:
            a.axvline(t_ev, color="gray", lw=0.6, alpha=0.6)
        ax[0].text(t_ev + 0.3, ax[0].get_ylim()[1] * 0.92, name, fontsize=7, rotation=90, va="top")
    fig.suptitle(f"Balone {CFG['name']} in MuJoCo: hover, climb, translate, yaw, gust, ceiling drift")
    fig.tight_layout(); fig.savefig(os.path.join(OUT, f"03_flight{SUF}.png"), dpi=120)
    print("wrote 03_flight.png")

    # optional still frame
    try:
        r = mujoco.Renderer(model, 480, 640)
        cam = mujoco.MjvCamera(); cam.lookat[:] = data.xipos[hull]; cam.distance = 3.0; cam.azimuth = 140; cam.elevation = -10
        r.update_scene(data, cam); img = r.render()
        import PIL.Image; PIL.Image.fromarray(img).save(os.path.join(OUT, "03_mujoco_frame.png"))
        print("wrote 03_mujoco_frame.png")
    except Exception as e:
        print("(no offscreen GL here:", str(e)[:60], ")")


if __name__ == "__main__":
    report(run())
