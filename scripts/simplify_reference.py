#!/usr/bin/env python3
"""
Ladder step 1: build a SIMPLIFIED REFERENCE from the real cello stem.

Analyzes phrase_cello_original.wav with the existing f0 trace
(cello_pitch_trace.json), measures the amplitude of harmonics k=1..K
frame-by-frame, and additively resynthesizes the phrase from only those
harmonics. The result keeps the musically important features (pitch
trajectory incl. vibrato, per-note envelope, bow swell, harmonic balance)
while throwing away everything else (noise, room, neighbour-instrument
bleed, dense upper partials).

Outputs (under public/analysis/appendix-sounds/layers/ladder/):
  phrase_cello_simplified_K<k>.wav      one per requested K
  harmonic_profile.json                 per-frame f0 + per-harmonic amps,
                                        plus per-note averaged harmonic
                                        gain ratios (the recipe for the
                                        parametric synth in step 2)
  simplified_vs_original_K<k>.png       paired spectrograms

Usage:
  .venv/bin/python scripts/simplify_reference.py [--klist 3,5,8]
"""
import argparse
import json
import wave
from pathlib import Path

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.signal import spectrogram

ROOT = Path(__file__).resolve().parent.parent
LAYERS = ROOT / "public/analysis/appendix-sounds/layers"
OUTDIR = LAYERS / "ladder"

HOP_S = 0.030  # analysis hop, matches the existing pitch-trace cadence
WIN_S = 0.060  # analysis window


def load_wav(path):
    with wave.open(str(path), "rb") as w:
        sr = w.getframerate()
        n = w.getnframes()
        ch = w.getnchannels()
        raw = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float64)
    if ch > 1:
        raw = raw.reshape(-1, ch).mean(axis=1)
    return raw / 32768.0, sr


def save_wav(path, x, sr):
    x = np.clip(x, -1.0, 1.0)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((x * 32767).astype(np.int16).tobytes())


def f0_track(frames, t_grid):
    """Continuous f0 over t_grid from the sparse pitch-trace frames.
    Holds the nearest measured f0 through unvoiced gaps so the
    resynthesis phase stays continuous."""
    ts = np.array([f["t"] for f in frames])
    f0s = np.array([f["f0_hz"] for f in frames])
    good = f0s > 0
    return np.interp(t_grid, ts[good], f0s[good])


def harmonic_amps(x, sr, t_grid, f0_grid, K):
    """Per-frame amplitude of harmonics 1..K via windowed DFT probes
    at k*f0 (Goertzel-style single-bin estimates)."""
    win_n = int(WIN_S * sr)
    hann = np.hanning(win_n)
    coherent_gain = hann.sum() / 2  # amplitude scale for a windowed sine
    amps = np.zeros((len(t_grid), K))
    for i, (tc, f0) in enumerate(zip(t_grid, f0_grid)):
        c = int(tc * sr)
        a = c - win_n // 2
        b = a + win_n
        if a < 0 or b > len(x):
            continue
        seg = x[a:b] * hann
        tt = np.arange(win_n) / sr
        for k in range(1, K + 1):
            fk = k * f0
            if fk >= sr / 2:
                break
            probe = np.exp(-2j * np.pi * fk * tt)
            amps[i, k - 1] = np.abs((seg * probe).sum()) / coherent_gain
    return amps


def resynth(sr, dur, t_grid, f0_grid, amps):
    """Additive resynthesis: each harmonic is a sine at k*f0(t) with
    amplitude a_k(t); phase is the integral of the instantaneous freq,
    so vibrato and note transitions come along for free."""
    n = int(dur * sr)
    t = np.arange(n) / sr
    f0_t = np.interp(t, t_grid, f0_grid)
    phase0 = 2 * np.pi * np.cumsum(f0_t) / sr
    y = np.zeros(n)
    K = amps.shape[1]
    for k in range(1, K + 1):
        a_t = np.interp(t, t_grid, amps[:, k - 1])
        y += a_t * np.sin(k * phase0)
    return y


def pair_png(xo, xc, sr, path, title_c):
    fig, axes = plt.subplots(2, 1, figsize=(12, 7), sharex=True)
    for ax, sig, title in ((axes[0], xo, "original"), (axes[1], xc, title_c)):
        f, tt, S = spectrogram(sig, sr, nperseg=2048, noverlap=1536)
        ax.pcolormesh(tt, f, 10 * np.log10(S + 1e-12), shading="gouraud", cmap="magma")
        ax.set_ylim(0, 3000)
        ax.set_ylabel("Hz")
        ax.set_title(title)
    axes[1].set_xlabel("s")
    fig.tight_layout()
    fig.savefig(path, dpi=90)
    plt.close(fig)


def note_profiles(t_grid, amps, notes):
    """Average harmonic gain ratios (relative to h1) inside each note's
    stable region — the compact recipe for the parametric synth."""
    out = {}
    for name, (a, b) in notes.items():
        sel = (t_grid >= a) & (t_grid <= b)
        if not sel.any():
            continue
        mean = amps[sel].mean(axis=0)
        ref = mean[0] if mean[0] > 0 else 1.0
        out[name] = {
            "window_s": [a, b],
            "h1_amp": float(ref),
            "ratios": [round(float(v / ref), 4) for v in mean],
        }
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--klist", default="3,5,8")
    args = ap.parse_args()
    klist = [int(k) for k in args.klist.split(",")]
    kmax = max(klist)

    OUTDIR.mkdir(parents=True, exist_ok=True)
    x, sr = load_wav(LAYERS / "phrase_cello_original.wav")
    dur = len(x) / sr
    trace = json.loads((LAYERS / "cello_pitch_trace.json").read_text())

    t_grid = np.arange(0, dur, HOP_S)
    f0_grid = f0_track(trace["frames"], t_grid)
    amps = harmonic_amps(x, sr, t_grid, f0_grid, kmax)

    # stable mid-note windows from the pitch-trace regions
    notes = {"g2": (0.35, 0.62), "a2": (0.85, 1.05), "d3": (1.7, 3.3)}
    profile = {
        "sr": sr,
        "duration_s": dur,
        "hop_s": HOP_S,
        "t": [round(float(v), 3) for v in t_grid],
        "f0_hz": [round(float(v), 2) for v in f0_grid],
        "harmonic_amps": [[round(float(a), 5) for a in row] for row in amps],
        "note_profiles": note_profiles(t_grid, amps, notes),
    }
    (OUTDIR / "harmonic_profile.json").write_text(json.dumps(profile))

    rms_o = float(np.sqrt((x**2).mean()))
    for K in klist:
        y = resynth(sr, dur, t_grid, f0_grid, amps[:, :K])
        rms_y = float(np.sqrt((y**2).mean()))
        if rms_y > 0:
            y *= rms_o / rms_y
        save_wav(OUTDIR / f"phrase_cello_simplified_K{K}.wav", y, sr)
        pair_png(x, y, sr, OUTDIR / f"simplified_vs_original_K{K}.png",
                 f"simplified (top {K} harmonics)")
        kept = np.sqrt((resynth(sr, dur, t_grid, f0_grid, amps[:, :K]) ** 2).mean())
        print(f"K={K}: rms(resynth)/rms(orig) before norm = {kept / rms_o:.3f}")

    print("note harmonic ratios (h1..h8, relative to h1):")
    for name, p in profile["note_profiles"].items():
        print(f"  {name}: {p['ratios']}")


if __name__ == "__main__":
    main()
