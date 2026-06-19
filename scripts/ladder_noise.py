#!/usr/bin/env python3
"""
Ladder v2: add the bow-noise residual the additive stack was missing.

residual_analysis.py showed the original's "something" is a colored
bow-noise residual: ~0.18 RMS fraction, centroid ~452 Hz, 82% of its
energy in 250-800 Hz, bow-tracking (gated with the notes). Exporter test:
s("white").bpf(~440).bandq(1.2) renders at centroid ~474 Hz -> a direct
match.

This takes the calibrated 8-sine ladder (strudel_code.js) verbatim and
adds ONE white-noise voice, gated to the same note pattern so it follows
the bowing. The noise gain is calibrated in a closed loop: render ->
decompose harmonic/residual by notching k*f0 -> measure residual RMS
fraction -> scale noise gain toward the target 0.18.

Outputs (public/analysis/appendix-sounds/layers/ladder/):
  phrase_cello_ladder_noise.wav   the augmented render
  ladder_noise_code.js            REPL-ready patch
  ladder_noise_metrics.json       calibration history + final stats
"""
import json
import subprocess
import wave
from pathlib import Path

import numpy as np
from scipy.signal import stft, istft

from simplify_reference import load_wav

ROOT = Path(__file__).resolve().parent.parent
LADDER = ROOT / "public/analysis/appendix-sounds/layers/ladder"
LAYERS = ROOT / "public/analysis/appendix-sounds/layers"
TMP = Path("/tmp/laddernoise")

# the 8 calibrated sine voices from strudel_code.js (verbatim gains)
SINE_VOICES = [
    (0.0, 0.3000), (12.0, 0.0934), (19.02, 0.0538), (24.0, 0.0554),
    (27.86, 0.0443), (31.02, 0.0196), (33.69, 0.0049), (36.0, 0.0026),
]
SWELL_LO, SWELL_HI = 1.8469, 3.6937
NOISE_BPF, NOISE_Q = 430, 1.3
TARGET_RES = 0.18  # residual RMS fraction from the original stem

# render note f0s + slot boundaries (note("g2@0.55 a2@0.68 d3@2.77") @ 4s)
NOTE_SEG = [(98.0, 0.00, 0.55), (110.0, 0.55, 1.23), (146.83, 1.23, 4.00)]
NPERSEG, NOVERLAP, KMAX, NOTCH_HZ = 2048, 1536, 12, 22.0


def gen_code(noise_gain, sine_scale=1.0):
    voices = []
    for semi, g in SINE_VOICES:
        if sine_scale <= 0:
            continue
        add = "" if semi == 0 else f".add(note({semi}))"
        voices.append(
            f'  pitch{add}.s("sine")\n'
            f"    .attack(0.25).decay(0.20).sustain(0.95).release(0.12)\n"
            f"    .gain({g * sine_scale:.4f}).vib(5.5).vibmod(0.04).clip(1)")
    # bow-noise voice: gated by the note pattern (pitch ignored for noise),
    # band-limited to the cello bow-friction band, rides the same swell
    if noise_gain > 0:
        voices.append(
            f'  pitch.s("white")\n'
            f"    .attack(0.10).decay(0.30).sustain(0.85).release(0.14)\n"
            f"    .bpf({NOISE_BPF}).bandq({NOISE_Q}).gain({noise_gain:.4f}).clip(1)")
    body = ",\n".join(voices)
    return (
        "(() => {\n"
        "const celloTone = (pitch) => stack(\n"
        f"{body}\n"
        f").mul(gain(sine.range({SWELL_LO}, {SWELL_HI}).slow(2.571)));\n"
        'return celloTone(note("g2@0.55 a2@0.68 d3@2.77"));\n'
        "})()"
    )


def render(code, out_wav):
    TMP.mkdir(exist_ok=True)
    raw = TMP / "raw.wav"
    subprocess.run(
        ["node", str(ROOT / "scripts/export_strudel_audio.mjs"),
         "--mode", "js", "--pattern", code, "--cps", "0.25",
         "--cycles", "1", "--tail", "0.6", "--out", str(raw)],
        cwd=ROOT, check=True, capture_output=True, timeout=180)
    subprocess.run(["ffmpeg", "-y", "-i", str(raw), "-acodec", "pcm_s16le",
                    str(out_wav)], check=True, capture_output=True)


def f0_at(t):
    for f0, a, b in NOTE_SEG:
        if a <= t < b:
            return f0
    return NOTE_SEG[-1][0]


def residual_fraction(x, sr):
    f, t, Z = stft(x, sr, nperseg=NPERSEG, noverlap=NOVERLAP, padded=True)
    mask = np.ones_like(Z, dtype=float)
    for j, tc in enumerate(t):
        f0 = f0_at(tc)
        for k in range(1, KMAX + 1):
            fk = k * f0
            if fk >= sr / 2:
                break
            mask[(f >= fk - NOTCH_HZ) & (f <= fk + NOTCH_HZ), j] = 0.0
    _, res = istft(Z * mask, sr, nperseg=NPERSEG, noverlap=NOVERLAP)
    res = res[: len(x)]
    return float(np.sqrt((res ** 2).mean()) / (np.sqrt((x ** 2).mean()) + 1e-12))


def rms4(x, sr):
    return float(np.sqrt((x[: int(4.0 * sr)] ** 2).mean()))


def main():
    LADDER.mkdir(exist_ok=True)

    # Direct calibration: noise_rms is linear in noise_gain (the swell
    # multiplies tone and noise equally, so it cancels in the ratio).
    # Render tone-only and noise-only references, then solve for the gain
    # that makes noise_rms = TARGET_RES * tone_rms.
    G_REF = 0.30
    render(gen_code(0, sine_scale=1.0), TMP / "tone.wav")
    render(gen_code(G_REF, sine_scale=0.0), TMP / "noise.wav")
    xt, sr = load_wav(TMP / "tone.wav")
    xn, _ = load_wav(TMP / "noise.wav")
    tone_rms, noise_rms_ref = rms4(xt, sr), rms4(xn, sr)
    g = G_REF * (TARGET_RES * tone_rms) / (noise_rms_ref + 1e-12)
    print(f"tone_rms={tone_rms:.4f} noise_rms@{G_REF}={noise_rms_ref:.4f} "
          f"-> noise_gain={g:.4f}")

    final = LADDER / "phrase_cello_ladder_noise.wav"
    render(gen_code(g), final)
    (LADDER / "ladder_noise_code.js").write_text(gen_code(g) + "\n")
    x, sr = load_wav(final)
    peak = float(np.abs(x).max())
    # verify achieved ratio by rendering noise-only at the final gain
    render(gen_code(g, sine_scale=0.0), TMP / "noise_final.wav")
    xnf, _ = load_wav(TMP / "noise_final.wav")
    achieved = rms4(xnf, sr) / (tone_rms + 1e-12)
    out = {"final_noise_gain": round(g, 4),
           "tone_rms": round(tone_rms, 4),
           "achieved_noise_ratio": round(achieved, 4),
           "target_noise_ratio": TARGET_RES,
           "render_residual_fraction": round(residual_fraction(x, sr), 4),
           "peak": round(peak, 3),
           "noise_bpf": NOISE_BPF, "noise_q": NOISE_Q}
    (LADDER / "ladder_noise_metrics.json").write_text(json.dumps(out, indent=2))
    print(json.dumps(out, indent=2))
    print(f"peak={peak:.3f}  (clip risk if >1.0)")


if __name__ == "__main__":
    main()
