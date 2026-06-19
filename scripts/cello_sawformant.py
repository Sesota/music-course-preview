#!/usr/bin/env python3
"""
v23 cello: gain-fixed sawtooth base + retuned body formant, CALIBRATED.

Finding from v22_gainfix_eval.py: applying the .mul(gain()) fix to v22
de-buzzes it (good) but alone it goes too dark (centroid 149 vs target
187) because the lpf(450) kills the cello body formant the target wants
most -- a BUMP at h4/h5 (~590-730 Hz for d3).

This keeps the richer sawtooth base (user's choice -- not pure sines) but:
  - raises the saw low-pass so h4/h5 survive,
  - adds/retunes a band-pass formant voice centered in the h4/h5 band,
  - swell via .mul(gain(...)) so per-voice gains actually apply,
  - calibrates the 4 voice gains in a closed loop against the real
    exporter to match the simplified-K5 d3 target ratios.

Voices (each near-diagonal on one harmonic group so the loop converges):
  1 sine  f0          -> h1   (low band / fundamental)
  2 saw   lpf(cut)    -> h2/h3 body lower
  3 bpf   form/q      -> h4/h5 body formant bump  (the signature)
  4 saw   lpf(hi)     -> gentle upper "air" so it doesn't read as pure
"""
import json
from pathlib import Path

import numpy as np

from parametric_cello import metrics, load_wav, pair_png
from strudel_ladder import render, harm_amps_window, NOTE_F0, NOTE_WIN, N_HARM

ROOT = Path(__file__).resolve().parent.parent
LAYERS = ROOT / "public/analysis/appendix-sounds/layers"
OUT = LAYERS / "v23-gainfix"

# structural (non-gain) params held fixed during gain calibration.
# One voice per harmonic group so the gain loop is near-diagonal AND so
# each voice's own low-pass/band-pass caps its upper leakage -> the h6-h8
# "buzz" (the overdone character) dies, while detuned-saw beating keeps it
# from sounding like pure sines.
LPF_H2 = 330      # voice 2: h2 (293), rolls off before h3
LPF_H3 = 520      # voice 3: h3 (440), fills the notch, caps below h6
FORM_F = 610      # voice 4: body formant; sits on h4(587), reaches h5(734)
FORM_Q = 4.5      # tight band -> steep skirt kills h6(880)+ buzz leak.
                  # must be SAWTOOTH (needs even h4; a triangle has no h4)

SWELL = "sine.range(0.85, 1.18).slow(2.571)"


def gen_code(g, master=1.0):
    g1, g2, g3, g4 = g
    lo, hi = 0.85 * master, 1.18 * master
    swell = f"sine.range({lo:.4f}, {hi:.4f}).slow(2.571)"
    return (
        "(() => {\n"
        "const celloTone = (pitch) => stack(\n"
        f'  pitch.s("sine")\n'
        f"    .attack(0.18).decay(0.20).sustain(0.95).release(0.16)\n"
        f"    .gain({g1:.4f}).vib(5.5).vibmod(0.04).clip(1),\n"
        f'  pitch.s("sawtooth").detune(0.05)\n'
        f"    .attack(0.18).decay(0.25).sustain(0.95).release(0.16)\n"
        f"    .lpf({LPF_H2}).gain({g2:.4f}).vib(5.5).vibmod(0.04).clip(1),\n"
        f'  pitch.s("sawtooth").detune(-0.05)\n'
        f"    .attack(0.18).decay(0.25).sustain(0.94).release(0.16)\n"
        f"    .lpf({LPF_H3}).gain({g3:.4f}).vib(5.5).vibmod(0.04).clip(1),\n"
        f'  pitch.s("sawtooth").detune(0.03)\n'
        f"    .attack(0.18).decay(0.25).sustain(0.92).release(0.16)\n"
        f"    .bpf({FORM_F}).bandq({FORM_Q}).gain({g4:.4f}).vib(5.5).vibmod(0.04).clip(1)\n"
        f").mul(gain({swell}));\n"
        'return celloTone(note("g2@0.55 a2@0.68 d3@2.77"));\n'
        "})()"
    )


def d3_ratios(x, sr):
    t0, t1 = NOTE_WIN["d3"]
    meas = harm_amps_window(x, sr, t0, t1, NOTE_F0["d3"], N_HARM)
    return meas / (meas[0] + 1e-12)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    simp, sr_s = load_wav(LAYERS / "ladder/phrase_cello_simplified_K5.wav")
    orig, sr_o = load_wav(LAYERS / "phrase_cello_original.wav")
    tgt = d3_ratios(simp, sr_s)  # target d3 harmonic ratios
    print("target d3 ratios:", [round(float(v), 3) for v in tgt])

    # voice -> the harmonic index it primarily controls (1-based)
    # v1->h1, v2->h2, v3->h3, v4->h4 (formant covers h4/h5)
    ctrl = {1: 1, 2: 2, 3: 3, 4: 4}
    g = np.array([0.10, 0.06, 0.05, 0.05])
    history = []

    for it in range(8):
        code = gen_code(g)
        wav = OUT / f"cal_iter{it}.wav"
        render(code, wav)
        x, sr = load_wav(wav)
        r = d3_ratios(x, sr)
        # multiply each voice gain toward its controlled harmonic's target.
        # the formant voice (v4) drives BOTH h4 and h5, so steer it by the
        # geometric mean of the two so neither overshoots.
        corr = np.ones(4)
        for vi, hi in ctrl.items():
            if vi == 1:
                continue  # h1 is the reference
            if vi == 4:
                t = np.sqrt(tgt[3] * tgt[4])
                m = np.sqrt(max(r[3], 1e-4) * max(r[4], 1e-4))
            else:
                t, m = tgt[hi - 1], max(r[hi - 1], 1e-4)
            corr[vi - 1] = np.clip(t / max(m, 1e-4), 0.4, 2.5)
        history.append({"iter": it,
                        "gains": [round(float(v), 4) for v in g],
                        "d3_ratios": [round(float(v), 3) for v in r],
                        "corr": [round(float(v), 3) for v in corr]})
        max_err = float(np.abs(np.log(corr[1:])).max())
        print(f"iter {it}: d3={[round(float(v),3) for v in r]} "
              f"corr={[round(float(v),3) for v in corr]} maxerr={max_err:.3f}")
        if max_err < 0.10:
            break
        g = g * corr

    # master gain: match simplified target RMS over the 4 s phrase
    x4 = x[: int(4.0 * sr)]
    master = float(np.sqrt((simp ** 2).mean()) /
                   (np.sqrt((x4 ** 2).mean()) + 1e-12))
    code = gen_code(g, master=master)
    final = OUT / "phrase_cello_v23.wav"
    render(code, final)
    (OUT / "strudel_code_v23.js").write_text(code + "\n")

    x, sr = load_wav(final)
    out = {"history": history,
           "final_gains": [round(float(v), 4) for v in g],
           "structural": {"lpf_h2": LPF_H2, "lpf_h3": LPF_H3,
                          "form_f": FORM_F, "form_q": FORM_Q},
           "metrics": {"v23": metrics(x, sr),
                       "target_simpK5": metrics(simp, sr_s),
                       "original": metrics(orig, sr_o)},
           "d3_ratios": {"v23": [round(float(v), 3) for v in d3_ratios(x, sr)],
                         "target": [round(float(v), 3) for v in tgt]}}
    (OUT / "v23_metrics.json").write_text(json.dumps(out, indent=2))
    print(json.dumps(out["metrics"], indent=2))
    print("d3 v23   :", out["d3_ratios"]["v23"])
    print("d3 target:", out["d3_ratios"]["target"])

    m = min(len(x), len(orig))
    pair_png(orig[:m], x[:m], sr, OUT / "v23_vs_original.png",
             "original stem", "v23 saw+formant (calibrated)")


if __name__ == "__main__":
    main()
