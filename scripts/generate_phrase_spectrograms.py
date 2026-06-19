#!/usr/bin/env python3
"""
Generate per-layer and paired spectrogram PNGs for the appendix-sounds
violin/cello A/B assets, plus a refreshed layer_pair_metrics.json.

Inputs (under public/analysis/appendix-sounds/layers/):
  phrase_<layer>_original.wav, phrase_<layer>_candidate.wav  for layer in {piano, cello, combined}

Outputs (same dir):
  phrase_<layer>_original_spectrogram.png
  phrase_<layer>_candidate_spectrogram.png
  phrase_<layer>_pair_spectrogram.png
  layer_pair_metrics.json
"""
import json, wave, sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.signal import spectrogram

LAYERS = ('piano', 'cello', 'combined')
ROOT = Path(__file__).resolve().parents[1] / 'public' / 'analysis' / 'appendix-sounds' / 'layers'


def load(path):
    with wave.open(str(path), 'rb') as w:
        ch, sr, n = w.getnchannels(), w.getframerate(), w.getnframes()
        x = np.frombuffer(w.readframes(n), dtype='<i2').astype(np.float64) / 32768.0
    if ch > 1:
        x = x.reshape(-1, ch).mean(axis=1)
    return x, sr


def metrics(x, sr):
    dur = len(x) / sr
    fl = int(sr * 0.02)
    rms = np.array([np.sqrt(np.mean(x[i:i + fl] ** 2)) for i in range(0, len(x) - fl, fl)])
    peak = rms.max() if len(rms) else 0
    thr = peak * 10 ** (-30 / 20)
    active = float(np.mean(rms > thr)) if peak > 0 else 0.0
    att = sum(1 for i in range(1, len(rms)) if rms[i - 1] < thr <= rms[i])
    win = np.hanning(len(x))
    X = np.abs(np.fft.rfft(x * win))
    f = np.fft.rfftfreq(len(x), 1 / sr)
    P = X ** 2
    Psum = P.sum() + 1e-12
    centroid = float((f * X).sum() / (X.sum() + 1e-12))
    cum = np.cumsum(P) / Psum
    roll = float(f[np.searchsorted(cum, 0.85)])
    band = lambda lo, hi: float(P[(f >= lo) & (f < hi)].sum() / Psum)
    return {
        'duration_s': round(dur, 3),
        'active_fraction': round(active, 3),
        'attacks_per_second_est': round(att / dur if dur else 0, 2),
        'spectral_centroid_mean_hz': round(centroid, 1),
        'rolloff85_mean_hz': round(roll, 1),
        'band_energy_ratio': {
            'low_0_250': round(band(0, 250), 3),
            'lowmid_250_800': round(band(250, 800), 3),
            'mid_800_2500': round(band(800, 2500), 3),
            'high_2500_8000': round(band(2500, 8000), 3),
        },
    }


def render_spectrogram(ax, x, sr, title):
    f, t, S = spectrogram(x, fs=sr, nperseg=2048, noverlap=1536, scaling='spectrum')
    S_db = 10 * np.log10(S + 1e-12)
    ax.pcolormesh(t, f, S_db, shading='auto', cmap='magma', vmin=-90, vmax=-30)
    ax.set_ylim(0, 4000)
    ax.set_xlabel('time (s)')
    ax.set_ylabel('Hz')
    ax.set_title(title)


def save_single(x, sr, path, title):
    fig, ax = plt.subplots(figsize=(8, 3.5), dpi=110)
    render_spectrogram(ax, x, sr, title)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def save_pair(xo, sro, xc, src, path, layer):
    fig, axes = plt.subplots(1, 2, figsize=(13, 4), dpi=110)
    render_spectrogram(axes[0], xo, sro, f'{layer} — original')
    render_spectrogram(axes[1], xc, src, f'{layer} — candidate')
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def main():
    out = {}
    for layer in LAYERS:
        orig_p = ROOT / f'phrase_{layer}_original.wav'
        cand_p = ROOT / f'phrase_{layer}_candidate.wav'
        if not orig_p.exists() or not cand_p.exists():
            print(f'skip {layer}: missing input', file=sys.stderr)
            continue
        xo, sro = load(orig_p)
        xc, src = load(cand_p)
        # Trim candidate to the original's duration so headless-export length jitter
        # doesn't shift the FFT window and bias amplitude-weighted centroid.
        target_len = int(round(len(xo) / sro * src))
        if len(xc) > target_len:
            xc = xc[:target_len]
        save_single(xo, sro, ROOT / f'phrase_{layer}_original_spectrogram.png', f'{layer} — original')
        save_single(xc, src, ROOT / f'phrase_{layer}_candidate_spectrogram.png', f'{layer} — candidate')
        save_pair(xo, sro, xc, src, ROOT / f'phrase_{layer}_pair_spectrogram.png', layer)
        mo, mc = metrics(xo, sro), metrics(xc, src)
        delta = {
            'active_fraction': round(mc['active_fraction'] - mo['active_fraction'], 3),
            'attacks_per_second_est': round(mc['attacks_per_second_est'] - mo['attacks_per_second_est'], 2),
            'spectral_centroid_mean_hz': round(mc['spectral_centroid_mean_hz'] - mo['spectral_centroid_mean_hz'], 1),
            'rolloff85_mean_hz': round(mc['rolloff85_mean_hz'] - mo['rolloff85_mean_hz'], 1),
            'band_energy_ratio': {
                k: round(mc['band_energy_ratio'][k] - mo['band_energy_ratio'][k], 3)
                for k in mo['band_energy_ratio']
            },
        }
        out[f'phrase_{layer}'] = {'original': mo, 'candidate': mc, 'delta': delta}
        print(f'{layer}: active {mo["active_fraction"]} -> {mc["active_fraction"]}  centroid {mo["spectral_centroid_mean_hz"]} -> {mc["spectral_centroid_mean_hz"]}')
    (ROOT / 'layer_pair_metrics.json').write_text(json.dumps(out, indent=2))


if __name__ == '__main__':
    main()
