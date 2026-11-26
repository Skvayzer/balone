"""Analyse a bench recording: A-weighted level and spectrum with the blade-passing
frequency marked.  Usage:
    python bench_analyze.py rec.wav [--rpm 3300] [--blades 3] [--cal 0.0] [--bg bg.wav]
--cal is the dB offset that makes a known source read right (optional); without it
levels are relative between recordings made with the same mic and gain.
"""
from __future__ import annotations

import argparse
import math
import wave

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def read_wav(path):
    with wave.open(path, "rb") as w:
        sr = w.getframerate()
        n = w.getnframes()
        sw = w.getsampwidth()
        ch = w.getnchannels()
        raw = w.readframes(n)
    dtype = {1: np.int8, 2: np.int16, 4: np.int32}[sw]
    x = np.frombuffer(raw, dtype=dtype).astype(np.float64)
    if ch > 1:
        x = x.reshape(-1, ch).mean(axis=1)
    x /= float(2 ** (8 * sw - 1))
    return sr, x


def a_weight_db(f):
    f = np.maximum(f, 1e-3)
    f2 = f * f
    ra = (12194 ** 2 * f2 * f2) / ((f2 + 20.6 ** 2) * np.sqrt((f2 + 107.7 ** 2) * (f2 + 737.9 ** 2))
                                   * (f2 + 12194 ** 2))
    return 20 * np.log10(ra) + 2.0


def spectrum(sr, x, nfft=8192):
    win = np.hanning(nfft)
    segs = [x[i:i + nfft] * win for i in range(0, len(x) - nfft, nfft // 2)]
    P = np.mean([np.abs(np.fft.rfft(s)) ** 2 for s in segs], axis=0)
    f = np.fft.rfftfreq(nfft, 1 / sr)
    P /= (win ** 2).sum() * sr
    return f, P


def level_dba(f, P, cal=0.0):
    w = 10 ** (a_weight_db(f) / 10)
    df = f[1] - f[0]
    p2 = np.sum(P * w) * df
    return 10 * np.log10(max(p2, 1e-20)) + 94.0 + cal


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("wav")
    ap.add_argument("--rpm", type=float, default=0.0)
    ap.add_argument("--blades", type=int, default=3)
    ap.add_argument("--cal", type=float, default=0.0)
    ap.add_argument("--bg", default=None, help="background recording for comparison")
    a = ap.parse_args()
    sr, x = read_wav(a.wav)
    f, P = spectrum(sr, x)
    la = level_dba(f, P, a.cal)
    print(f"A-weighted level: {la:.1f} dB{'A' if a.cal else ' (relative)'}")
    if a.bg:
        sb, xb = read_wav(a.bg)
        fb, Pb = spectrum(sb, xb)
        print(f"background:       {level_dba(fb, Pb, a.cal):.1f} dB")
    fig, ax = plt.subplots(figsize=(10, 4.5))
    db = 10 * np.log10(P + 1e-20) + 94 + a.cal
    ax.semilogx(f[1:], db[1:], lw=0.8, label="recording")
    if a.bg:
        ax.semilogx(fb[1:], 10 * np.log10(Pb[1:] + 1e-20) + 94 + a.cal, lw=0.8, alpha=0.6, label="background")
    if a.rpm > 0:
        bpf = a.blades * a.rpm / 60
        for k in range(1, 6):
            ax.axvline(bpf * k, color="r", lw=0.7, alpha=0.5)
        ax.text(bpf * 1.05, ax.get_ylim()[1] - 6, f"BPF {bpf:.0f} Hz", color="r")
        ax.axvline(a.rpm / 60, color="orange", lw=0.7, alpha=0.7)
        ax.text(a.rpm / 60 * 1.05, ax.get_ylim()[1] - 12, "shaft rate (imbalance)", color="orange", fontsize=8)
    ax.set_xlim(20, sr / 2); ax.set_xlabel("Hz"); ax.set_ylabel("dB (rel)"); ax.grid(alpha=.3, which="both")
    ax.legend(); ax.set_title(f"{a.wav}: {la:.1f} dB A-weighted")
    out = a.wav.rsplit(".", 1)[0] + "_spectrum.png"
    fig.tight_layout(); fig.savefig(out, dpi=120)
    print("wrote", out)


if __name__ == "__main__":
    main()
