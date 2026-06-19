#!/usr/bin/env python3
"""
Ladder step 2: parametric additive cello — the "easy script" synth.

Unlike simplify_reference.py (which resynthesizes from measured per-frame
data), this renders the phrase from a SMALL explicit parameter recipe:

  - one fixed spectral envelope H(f)        -> constant tone across notes
    (per-note harmonic ratios emerge from where each note's harmonics
    land on the same curve, like a real instrument body)
  - per-note amplitude breakpoints          -> attack ramp, plateau, swell
  - fast shallow vibrato                    -> warmth without detune

Every parameter here must have a plausible Strudel translation
(sine-voice stack + fixed filters + gain envelope), which is ladder step 3.

Outputs (public/analysis/appendix-sounds/layers/ladder/):
  phrase_cello_parametric.wav
  parametric_vs_simplified.png   paired spectrogram vs the K5 simplified ref
  parametric_metrics.json        band/centroid metrics vs simplified + original
"""
import json
import wave
from pathlib import Path

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.signal import spectrogram

ROOT = Path(__file__).resolve().parent.parent
LADDER = ROOT / "public/analysis/appendix-sounds/layers/ladder"
LAYERS = ROOT / "public/analysis/appendix-sounds/layers"

# ----------------------------------------------------------------------
# THE RECIPE — everything the synth knows about the phrase.
# ----------------------------------------------------------------------
PARAMS = {
    # fixed body/spectral envelope H(f): (freq Hz, linear amp) breakpoints,
    # fitted from the pooled per-note harmonic measurements
    "spectral_envelope": [
        (80, 0.18), (98, 0.20), (110, 0.21), (146, 0.31),
        (195, 0.14), (220, 0.13), (291, 0.075), (330, 0.045),
        (390, 0.085), (436, 0.048), (546, 0.060), (585, 0.048),
        (655, 0.055), (730, 0.038), (780, 0.016), (875, 0.012),
        (1020, 0.002), (1200, 0.001),
    ],
    "n_harmonics": 8,
    # notes: (midi-ish f0 Hz, start s, end s, amplitude breakpoints
    #         [(rel pos 0..1, gain)] applied within the note)
    "notes": [
        {"name": "g2", "f0": 97.5, "t": (0.00, 0.55),
         "amp": [(0.0, 0.25), (1.0, 1.0)]},                       # slow ramp in
        {"name": "a2", "f0": 109.2, "t": (0.55, 1.23),
         "amp": [(0.0, 1.0), (0.55, 0.95), (1.0, 0.55)]},          # plateau, taper
        {"name": "d3", "f0": 145.8, "t": (1.23, 4.00),
         "amp": [(0.0, 0.48), (0.30, 0.45), (0.48, 1.0),
                 (0.70, 0.50), (1.0, 0.42)]},                      # big mid swell
    ],
    "attack_s": 0.04,        # short anti-click edge smoothing, every note
    "release_s": 0.12,
    "vibrato_hz": 5.5,
    "vibrato_semitones": 0.04,
    "duration_s": 4.0,
}
# ----------------------------------------------------------------------


def save_wav(path, x, sr):
    x = np.clip(x, -1.0, 1.0)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((x * 32767).astype(np.int16).tobytes())


def load_wav(path):
    with wave.open(str(path), "rb") as w:
        sr = w.getframerate()
        ch = w.getnchannels()
        raw = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16)
    x = raw.astype(np.float64) / 32768.0
    if ch > 1:  # exporter WAVs are stereo — de-interleave or pitch reads halved
        x = x.reshape(-1, ch).mean(axis=1)
    return x, sr


def H(f, env):
    fs = np.array([p[0] for p in env], dtype=float)
    amps = np.array([p[1] for p in env], dtype=float)
    return np.interp(f, fs, amps, left=amps[0], right=0.0)


def render(sr=44100):
    P = PARAMS
    n = int(P["duration_s"] * sr)
    t = np.arange(n) / sr
    y = np.zeros(n)
    for note in P["notes"]:
        a, b = note["t"]
        i0, i1 = int(a * sr), int(b * sr)
        tn = t[i0:i1] - a
        dur = b - a
        # vibrato as frequency modulation around f0
        vib = 2 ** (P["vibrato_semitones"] / 12
                    * np.sin(2 * np.pi * P["vibrato_hz"] * tn))
        f0_t = note["f0"] * vib
        phase = 2 * np.pi * np.cumsum(f0_t) / sr
        # amplitude envelope from breakpoints + edge smoothing
        pos = np.array([p[0] for p in note["amp"]])
        g = np.array([p[1] for p in note["amp"]])
        amp = np.interp(tn / dur, pos, g)
        edge = np.minimum(np.minimum(tn / P["attack_s"],
                                     (dur - tn) / P["release_s"]), 1.0)
        amp *= np.clip(edge, 0.0, 1.0)
        sig = np.zeros(i1 - i0)
        for k in range(1, P["n_harmonics"] + 1):
            gk = H(k * note["f0"], P["spectral_envelope"])
            if gk <= 0:
                continue
            sig += gk * np.sin(k * phase)
        y[i0:i1] += amp * sig
    return y, sr


def metrics(x, sr):
    f, tt, S = spectrogram(x, sr, nperseg=2048, noverlap=1024)
    p = S.mean(axis=1)
    tot = p.sum() + 1e-12
    cen = float((f * p).sum() / tot)
    bands = {"low_0_250": (0, 250), "lowmid_250_800": (250, 800),
             "mid_800_2k": (800, 2000), "high_2k_up": (2000, sr / 2)}
    br = {k: float(p[(f >= a) & (f < b)].sum() / tot) for k, (a, b) in bands.items()}
    frame_rms = np.sqrt((S.sum(axis=0)))
    act = float((frame_rms > frame_rms.max() * 10 ** (-30 / 20)).mean())
    return {"spectral_centroid_mean_hz": round(cen, 1),
            "band_energy_ratio": {k: round(v, 3) for k, v in br.items()},
            "active_fraction": round(act, 3)}


def pair_png(xa, xb, sr, path, ta, tb):
    fig, axes = plt.subplots(2, 1, figsize=(12, 7), sharex=True)
    for ax, sig, title in ((axes[0], xa, ta), (axes[1], xb, tb)):
        f, tt, S = spectrogram(sig, sr, nperseg=2048, noverlap=1536)
        ax.pcolormesh(tt, f, 10 * np.log10(S + 1e-12), shading="gouraud", cmap="magma")
        ax.set_ylim(0, 1600)
        ax.set_ylabel("Hz")
        ax.set_title(title)
    axes[1].set_xlabel("s")
    fig.tight_layout()
    fig.savefig(path, dpi=90)
    plt.close(fig)


def main():
    simp, sr_s = load_wav(LADDER / "phrase_cello_simplified_K5.wav")
    orig, sr_o = load_wav(LAYERS / "phrase_cello_original.wav")
    y, sr = render(sr=sr_s)
    # match loudness to the simplified target
    y *= np.sqrt((simp ** 2).mean()) / (np.sqrt((y ** 2).mean()) + 1e-12)
    save_wav(LADDER / "phrase_cello_parametric.wav", y, sr)

    # resample-free comparison requires equal sr; render() uses 44.1k —
    # if stems differ, trust their own sr for their own metrics
    out = {
        "parametric": metrics(y, sr),
        "simplified_K5": metrics(simp, sr_s),
        "original": metrics(orig, sr_o),
    }
    (LADDER / "parametric_metrics.json").write_text(json.dumps(out, indent=2))
    print(json.dumps(out, indent=2))
    if sr == sr_s:
        m = min(len(y), len(simp))
        pair_png(simp[:m], y[:m], sr, LADDER / "parametric_vs_simplified.png",
                 "simplified reference (K5)", "parametric synth")
    else:
        pair_png(simp, simp, sr_s, LADDER / "parametric_vs_simplified.png",
                 "simplified reference (K5)", "simplified reference (K5)")
        print(f"NOTE: sr mismatch parametric {sr} vs simplified {sr_s}")


if __name__ == "__main__":
    main()
