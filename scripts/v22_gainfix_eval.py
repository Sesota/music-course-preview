#!/usr/bin/env python3
"""
Evaluate the v22 sawtooth cello with the .gain()-override bug FIXED.

User verdict: the additive ladder cello is too pure; the v22 "overdone"
version is distant on the other side. Hypothesis: v22 was only overdone
because the outer chained .gain(sine.range(...)) REPLACED every per-voice
gain (saws designed at 0.03-0.05 actually played at ~1.0). Swapping it for
.mul(gain(...)) should restore the designed balance and pull the timbre
back toward the target from the rich side.

This renders BOTH the buggy and the fixed patch, measures each against the
simplified K5 target + the original stem, and writes a candidate dir that
does NOT overwrite the ladder result (kept for comparison).
"""
import json
from pathlib import Path

import numpy as np

from parametric_cello import metrics, load_wav, pair_png
from strudel_ladder import render, harm_amps_window, NOTE_F0, NOTE_WIN, N_HARM

ROOT = Path(__file__).resolve().parent.parent
LAYERS = ROOT / "public/analysis/appendix-sounds/layers"
OUT = LAYERS / "v23-gainfix"

VOICES = """\
  pitch.s("sawtooth").detune(0.04)
    .attack(0.18).decay(0.25).sustain(0.95).release(0.16)
    .lpf(450).gain(0.05).vib(5.5).vibmod(0.04).clip(1),
  pitch.s("sawtooth").detune(-0.04)
    .attack(0.20).decay(0.25).sustain(0.95).release(0.16)
    .lpf(450).gain(0.04).vib(5.5).vibmod(0.04).clip(1),
  pitch.s("sawtooth")
    .attack(0.18).decay(0.25).sustain(0.94).release(0.16)
    .bpf(450).bandq(2).gain(0.03).vib(5.5).vibmod(0.03).clip(1),
  pitch.s("sine")
    .attack(0.18).decay(0.20).sustain(0.92).release(0.16)
    .gain(0.10).vib(5.5).vibmod(0.02).clip(1)"""

SWELL = "sine.range(0.85, 1.18).slow(2.571)"


def patch(scale):
    """scale='.gain(' reproduces the bug; '.mul(gain(' is the fix."""
    if scale == "bug":
        tail = f").gain({SWELL})"
    else:
        tail = f").mul(gain({SWELL}))"
    return (
        "(() => {\n"
        "const celloTone = (pitch) => stack(\n"
        f"{VOICES}\n"
        f"{tail};\n"
        'return celloTone(note("g2@0.55 a2@0.68 d3@2.77"));\n'
        "})()"
    )


def measure(x, sr):
    out = {"metrics": metrics(x, sr), "ratios": {}}
    for name, (t0, t1) in NOTE_WIN.items():
        meas = harm_amps_window(x, sr, t0, t1, NOTE_F0[name], N_HARM)
        r = meas / (meas[0] + 1e-12)
        out["ratios"][name] = [round(float(v), 3) for v in r]
    return out


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    simp, sr_s = load_wav(LAYERS / "ladder/phrase_cello_simplified_K5.wav")
    orig, sr_o = load_wav(LAYERS / "phrase_cello_original.wav")

    report = {"reference": {
        "simplified_K5": measure(simp, sr_s),
        "original": measure(orig, sr_o)}}

    for tag in ("bug", "fix"):
        code = patch(tag)
        wav = OUT / f"phrase_cello_{tag}.wav"
        render(code, wav)
        x, sr = load_wav(wav)
        report[tag] = measure(x, sr)
        (OUT / f"strudel_code_{tag}.js").write_text(code + "\n")
        a = x[: min(len(x), len(orig))]
        b = orig[: len(a)]
        pair_png(b, a, sr, OUT / f"{tag}_vs_original.png",
                 "original stem", f"v22 {tag}")

    (OUT / "eval.json").write_text(json.dumps(report, indent=2))
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
