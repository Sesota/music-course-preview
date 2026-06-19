"""Declarative spec for Lesson 02: FFT comparison across waveform shapes."""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from anim.animation_constants import Typography
from anim.video_dsl import Audio, DeclarativeScene, Scene, Video, Write, FadeIn, Animate, FadeOut
from anim.video_dsl.components import Title, WaveformFFTDemo


def sine_spectrum(count: int) -> list[float]:
    return [1.0 if i == 1 else 0.0 for i in range(1, count + 1)]


def square_spectrum(count: int) -> list[float]:
    amps = []
    for i in range(1, count + 1):
        amps.append((1.0 / i) if i % 2 == 1 else 0.0)
    return amps


def sawtooth_spectrum(count: int) -> list[float]:
    return [1.0 / i for i in range(1, count + 1)]


def triangle_spectrum(count: int) -> list[float]:
    amps = []
    odd_index = 0
    for i in range(1, count + 1):
        if i % 2 == 0:
            amps.append(0.0)
            continue
        amps.append(1.0 / (i * i))
        odd_index += 1
    return amps


PATTERNS = {
    "sine": 'note("c3").s("sine").gain(0.5).attack(0.01).decay(0.1).sustain(1.0).release(0.3)',
    "square": 'note("c3").s("square").gain(0.5).attack(0.01).decay(0.1).sustain(1.0).release(0.3)',
    "sawtooth": 'note("c3").s("sawtooth").gain(0.5).attack(0.01).decay(0.1).sustain(1.0).release(0.3)',
    "triangle": 'note("c3").s("triangle").gain(0.5).attack(0.01).decay(0.1).sustain(1.0).release(0.3)',
}

video = Video(
    title="Lesson 02 · Sound Lab · Waveform FFT",
    duration=20,
    pattern="",
    audio=Audio(
        pattern_file="",
        voiceover_service="gtts",
        gain=-6.0,
    ),
)

scene = Scene(
    name="waveform_fft",
    duration=20,
    voiceover="",
    audio=[
        video.audio.play(
            pattern=PATTERNS["sine"],
            pattern_mode="js",
            sync_with="voiceover_start",
            pattern_cps=0.3,
            start_after=1.5,
            duration=2.8,
            fade_out=0.3,
            pattern_cycles=2,
        ),
        video.audio.play(
            pattern=PATTERNS["square"],
            pattern_mode="js",
            sync_with="voiceover_start",
            pattern_cps=0.3,
            start_after=5.8,
            duration=2.8,
            fade_out=0.3,
            pattern_cycles=2,
        ),
        video.audio.play(
            pattern=PATTERNS["sawtooth"],
            pattern_mode="js",
            sync_with="voiceover_start",
            pattern_cps=0.3,
            start_after=10.1,
            duration=2.8,
            fade_out=0.3,
            pattern_cycles=2,
        ),
        video.audio.play(
            pattern=PATTERNS["triangle"],
            pattern_mode="js",
            sync_with="voiceover_start",
            pattern_cps=0.3,
            start_after=14.4,
            duration=2.8,
            fade_out=0.3,
            pattern_cycles=2,
        ),
    ],
    visuals=[
        Write(
            target=Title(
                text="Waveform FFT Fingerprints",
                font_size=Typography.SECTION,
                color="#58C4DD",
                ref_name="fft_title",
            ),
            duration=1.0,
        ),
        FadeIn(
            target=WaveformFFTDemo(
                amplitudes=sine_spectrum(8),
                timbre_label="Sine Spectrum",
                ref_name="fft_demo",
            ),
            duration=1.0,
        ),
        Animate(
            target=WaveformFFTDemo(ref_name="fft_demo", amplitudes=[]),
            params={
                "action": "transition",
                "amplitudes": square_spectrum(8),
                "label": "Square Spectrum",
            },
            duration=2.0,
        ),
        Animate(
            target=WaveformFFTDemo(ref_name="fft_demo", amplitudes=[]),
            params={
                "action": "transition",
                "amplitudes": sawtooth_spectrum(8),
                "label": "Sawtooth Spectrum",
            },
            duration=2.0,
        ),
        Animate(
            target=WaveformFFTDemo(ref_name="fft_demo", amplitudes=[]),
            params={
                "action": "transition",
                "amplitudes": triangle_spectrum(8),
                "label": "Triangle Spectrum",
            },
            duration=2.0,
        ),
        FadeOut(target="fft_title", duration=0.6),
    ],
)

video.scenes = [scene]


class Lesson02WaveformFFTScene(DeclarativeScene):
    """Declarative scene for waveform FFT comparison."""

    video = video
