#!/usr/bin/env python3
"""
Harmonic / residual decomposition of the cello stem.

User feedback: the additive ladder sounds better than the saw v23, but
both lack a hard-to-verbalize quality from the original, and the
simplified (top-K additive) reference is "far simplified / low quality".
Hypothesis: the missing thing is the RESIDUAL -- the broadband bow-noise /
rosin texture / attack chiff that pure-harmonic resynthesis discards.

Method (SMS-style): STFT the original; for every frame, notch out narrow
bands around each k*f0(t); inverse-transform the remainder -> residual.
Keeping the notched-out part -> harmonic-only. Then characterize the
residual so we can decide whether (and how) to model it in Strudel with
noise().

Outputs (public/analysis/appendix-sounds/layers/ladder/):
  phrase_cello_harmonic.wav     harmonic-only reconstruction
  phrase_cello_residual.wav     residual (what additive throws away)
  residual_profile.json         energy fraction, band shape, time envelope
"""
import json
from pathlib import Path

import numpy as np
from scipy.signal import stft, istft

from simplify_reference import load_wav, save_wav, f0_track

ROOT = Path(__file__).resolve().parent.parent
LAYERS = ROOT / "public/analysis/appendix-sounds/layers"
OUTDIR = LAYERS / "ladder"

NPERSEG = 2048
NOVERLAP = 1536
KMAX = 12          # notch this many harmonics
NOTCH_HZ = 22.0    # half-width of the notch around each harmonic


def band_ratios(x, sr):
    f = np.fft.rfftfreq(len(x), 1 / sr)
    P = np.abs(np.fft.rfft(x)) ** 2
    tot = P.sum() + 1e-12
    bands = [(0, 250), (250, 800), (800, 2000), (2000, 6000), (6000, sr / 2)]
    out = {}
    for lo, hi in bands:
        m = (f >= lo) & (f < hi)
        out[f"{lo}_{int(hi)}"] = round(float(P[m].sum() / tot), 3)
    cen = float((f * P).sum() / tot)
    return cen, out


def main():
    x, sr = load_wav(LAYERS / "phrase_cello_original.wav")
    dur = len(x) / sr
    trace = json.loads((LAYERS / "cello_pitch_trace.json").read_text())

    f, t, Z = stft(x, sr, nperseg=NPERSEG, noverlap=NOVERLAP, padded=True)
    f0_t = f0_track(trace["frames"], t)

    mask = np.ones_like(Z, dtype=float)  # 1 = keep as residual
    for j, f0 in enumerate(f0_t):
        if f0 <= 0:
            continue
        for k in range(1, KMAX + 1):
            fk = k * f0
            if fk >= sr / 2:
                break
            mask[(f >= fk - NOTCH_HZ) & (f <= fk + NOTCH_HZ), j] = 0.0

    Zres = Z * mask
    Zharm = Z * (1 - mask)
    _, res = istft(Zres, sr, nperseg=NPERSEG, noverlap=NOVERLAP)
    _, harm = istft(Zharm, sr, nperseg=NPERSEG, noverlap=NOVERLAP)
    res = res[: len(x)]
    harm = harm[: len(x)]

    save_wav(OUTDIR / "phrase_cello_residual.wav", res, sr)
    save_wav(OUTDIR / "phrase_cello_harmonic.wav", harm, sr)

    rms = lambda v: float(np.sqrt((v ** 2).mean()))
    res_frac = rms(res) / (rms(x) + 1e-12)
    cen_r, bands_r = band_ratios(res, sr)
    cen_x, bands_x = band_ratios(x, sr)

    # residual time envelope (200 ms RMS windows) -> is it attack-heavy or
    # sustained bow texture?
    win = int(0.05 * sr)
    env = [round(float(np.sqrt((res[i:i + win] ** 2).mean())), 4)
           for i in range(0, len(res) - win, win)]

    prof = {
        "residual_energy_fraction": round(res_frac, 3),
        "residual_energy_pct_of_total": round(100 * res_frac ** 2 /
                                              (1 + res_frac ** 2), 1),
        "residual_centroid_hz": round(cen_r, 1),
        "original_centroid_hz": round(cen_x, 1),
        "residual_bands": bands_r,
        "original_bands": bands_x,
        "residual_env_50ms": env,
    }
    (OUTDIR / "residual_profile.json").write_text(json.dumps(prof, indent=2))
    print(json.dumps({k: v for k, v in prof.items()
                      if k != "residual_env_50ms"}, indent=2))
    print("residual env (50ms RMS), first 1.2s:",
          env[: int(1.2 / 0.05)])
    print("peak env:", max(env), "at frame", env.index(max(env)),
          f"(~{env.index(max(env)) * 0.05:.2f}s)")


if __name__ == "__main__":
    main()
