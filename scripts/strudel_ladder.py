#!/usr/bin/env python3
"""
Ladder step 3: translate the parametric recipe to Strudel and CALIBRATE.

The Strudel patch is an additive stack of 8 sine voices at harmonic
intervals (+12, +19.02, +24, ... semitones). Per-voice gains start from
the recipe's spectral envelope H(k*f0_d3) and are then corrected in a
closed loop: render through the real headless exporter, measure each
harmonic's amplitude per note, multiply each voice gain by the
(duration-weighted) target/measured ratio, repeat. This removes any
guesswork about what the export engine does to levels.

Outputs (public/analysis/appendix-sounds/layers/ladder/):
  phrase_cello_strudel.wav      calibrated render (sanitized)
  strudel_code.js               final patch (REPL-ready body)
  strudel_vs_parametric.png     paired spectrogram vs step-2 synth
  strudel_vs_original.png       paired spectrogram vs real stem
  strudel_metrics.json          calibration history + final metrics
"""
import json
import subprocess
import wave
from pathlib import Path

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.signal import spectrogram

from parametric_cello import PARAMS, H, metrics, load_wav, pair_png

ROOT = Path(__file__).resolve().parent.parent
LADDER = ROOT / "public/analysis/appendix-sounds/layers/ladder"
LAYERS = ROOT / "public/analysis/appendix-sounds/layers"
TMP = Path("/tmp/strudeltest")

N_HARM = PARAMS["n_harmonics"]
SEMIS = [round(12 * np.log2(k), 2) for k in range(1, N_HARM + 1)]
# equal-tempered frequencies of the Strudel notes (not the stem's exact f0s)
NOTE_F0 = {"g2": 98.0, "a2": 110.0, "d3": 146.83}
NOTE_WIN = {"g2": (0.30, 0.50), "a2": (0.70, 1.10), "d3": (1.60, 3.20)}
NOTE_W = {"g2": 0.1375, "a2": 0.17, "d3": 0.6925}  # slot-duration weights


def gen_code(trims, master=1.0):
    voices = []
    for k, (semi, g) in enumerate(zip(SEMIS, trims), start=1):
        add = "" if semi == 0 else f".add(note({semi}))"
        voices.append(
            f"  pitch{add}.s(\"sine\")\n"
            f"    .attack(0.25).decay(0.20).sustain(0.95).release(0.12)\n"
            f"    .gain({g:.4f}).vib(5.5).vibmod(0.04).clip(1)"
        )
    body = ",\n".join(voices)
    lo, hi = 0.5 * master, 1.0 * master
    return (
        "(() => {\n"
        "const celloTone = (pitch) => stack(\n"
        f"{body}\n"
        # .mul(gain(...)) MULTIPLIES the per-voice gains; a chained .gain()
        # would REPLACE them (controls are last-wins)
        f").mul(gain(sine.range({lo:.4f}, {hi:.4f}).slow(2.571)));\n"
        "return celloTone(note(\"g2@0.55 a2@0.68 d3@2.77\"));\n"
        "})()"
    )


def render(code, out_wav):
    TMP.mkdir(exist_ok=True)
    raw = TMP / "ladder_raw.wav"
    subprocess.run(
        ["node", str(ROOT / "scripts/export_strudel_audio.mjs"),
         "--mode", "js", "--pattern", code, "--cps", "0.25",
         "--cycles", "1", "--tail", "0.6", "--out", str(raw)],
        cwd=ROOT, check=True, capture_output=True, timeout=180)
    subprocess.run(
        ["ffmpeg", "-y", "-i", str(raw), "-acodec", "pcm_s16le", str(out_wav)],
        check=True, capture_output=True)


def harm_amps_window(x, sr, t0, t1, f0, K):
    """Mean amplitude of harmonics 1..K inside [t0,t1] via 60ms probes."""
    win_n = int(0.060 * sr)
    hann = np.hanning(win_n)
    cg = hann.sum() / 2
    centers = np.arange(t0, t1, 0.03)
    rows = []
    for tc in centers:
        a = int(tc * sr) - win_n // 2
        b = a + win_n
        if a < 0 or b > len(x):
            continue
        seg = x[a:b] * hann
        tt = np.arange(win_n) / sr
        rows.append([
            np.abs((seg * np.exp(-2j * np.pi * k * f0 * tt)).sum()) / cg
            for k in range(1, K + 1)])
    return np.array(rows).mean(axis=0)


def targets():
    """Per-note target harmonic ratios (rel h1) from the recipe envelope."""
    out = {}
    for name, f0 in NOTE_F0.items():
        amps = np.array([H(k * f0, PARAMS["spectral_envelope"])
                         for k in range(1, N_HARM + 1)])
        out[name] = amps / amps[0]
    return out


def main():
    LADDER.mkdir(exist_ok=True)
    tgt = targets()
    trims = np.array([H(k * NOTE_F0["d3"], PARAMS["spectral_envelope"])
                      for k in range(1, N_HARM + 1)])
    trims = trims / trims.max() * 0.30  # sane absolute level for the stack
    history = []

    for it in range(3):
        code = gen_code(trims)
        out = TMP / f"ladder_iter{it}.wav"
        render(code, out)
        x, sr = load_wav(out)
        err_rows = {}
        corr = np.ones(N_HARM)
        for name, (t0, t1) in NOTE_WIN.items():
            meas = harm_amps_window(x, sr, t0, t1, NOTE_F0[name], N_HARM)
            meas_r = meas / (meas[0] + 1e-12)
            ratio = tgt[name] / np.maximum(meas_r, 1e-6)
            err_rows[name] = [round(float(v), 3) for v in meas_r]
            corr *= ratio ** NOTE_W[name]
        corr = np.clip(corr, 0.25, 4.0)
        corr[0] = 1.0  # h1 is the reference point
        max_err = float(np.abs(np.log(corr[1:])).max())
        history.append({"iter": it,
                        "measured_ratios": err_rows,
                        "correction": [round(float(c), 3) for c in corr],
                        "max_log_err": round(max_err, 3)})
        print(f"iter {it}: max |log correction| = {max_err:.3f}")
        for name in NOTE_WIN:
            print(f"  {name} measured {err_rows[name]}")
            print(f"  {name} target   {[round(float(v),3) for v in tgt[name]]}")
        if max_err < 0.08:
            break
        trims = trims * corr

    # master gain: match the parametric render's RMS over the 4s phrase
    para, sr_p = load_wav(LADDER / "phrase_cello_parametric.wav")
    seg = x[: int(4.0 * sr)]
    master = float(np.sqrt((para ** 2).mean()) /
                   (np.sqrt((seg ** 2).mean()) + 1e-12))
    code = gen_code(trims, master=master)
    final = LADDER / "phrase_cello_strudel.wav"
    render(code, final)
    (LADDER / "strudel_code.js").write_text(code + "\n")

    x, sr = load_wav(final)
    simp, sr_s = load_wav(LADDER / "phrase_cello_simplified_K5.wav")
    orig, sr_o = load_wav(LAYERS / "phrase_cello_original.wav")
    out = {"history": history,
           "final": {"strudel": metrics(x, sr),
                     "parametric": metrics(para, sr_p),
                     "simplified_K5": metrics(simp, sr_s),
                     "original": metrics(orig, sr_o)}}
    (LADDER / "strudel_metrics.json").write_text(json.dumps(out, indent=2))
    print(json.dumps(out["final"], indent=2))

    def match(a, b, sra, srb):
        if sra != srb:  # naive linear resample of b to sra for display only
            b = np.interp(np.arange(int(len(b) * sra / srb)) / sra,
                          np.arange(len(b)) / srb, b)
        m = min(len(a), len(b))
        return a[:m], b[:m]

    a, b = match(x, para, sr, sr_p)
    pair_png(b, a, sr, LADDER / "strudel_vs_parametric.png",
             "parametric synth (python)", "strudel (calibrated)")
    a, b = match(x, orig, sr, sr_o)
    pair_png(b, a, sr, LADDER / "strudel_vs_original.png",
             "original stem", "strudel (calibrated)")


if __name__ == "__main__":
    main()
