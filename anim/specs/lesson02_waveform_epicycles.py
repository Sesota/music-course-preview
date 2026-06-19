"""Declarative spec for Lesson 02: Waveform Epicycles."""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from anim.animation_constants import Typography
from anim.video_dsl import Audio, DeclarativeScene, Scene, Video, Write, FadeIn, Animate, FadeOut
from anim.video_dsl.components import EpicycleWaveDemo, Title


def build_sine_harmonics(count: int) -> list[tuple[int, float]]:
    return [(n, 1.0 if idx == 0 else 0.0) for idx, n in enumerate(range(1, 2 * count, 2))]


def build_square_harmonics(count: int) -> list[tuple[int, float]]:
    return [(n, 1.0 / n) for n in range(1, 2 * count, 2)]


def build_sawtooth_harmonics(count: int) -> list[tuple[int, float]]:
    return [(n, ((-1) ** (n + 1)) * (1.0 / n)) for n in range(1, count + 1)]


def build_triangle_harmonics(count: int) -> list[tuple[int, float]]:
    harmonics = []
    for idx, n in enumerate(range(1, 2 * count, 2)):
        sign = -1 if idx % 2 else 1
        harmonics.append((n, sign * (1.0 / (n * n))))
    return harmonics


PATTERNS = {
    "sine": 'note("c3").s("sine").gain(0.55).attack(0.01).decay(0.1).sustain(0.8).release(0.3)',
    "square": 'note("c3").s("square").gain(0.55).attack(0.01).decay(0.1).sustain(0.8).release(0.3)',
    "sawtooth": 'note("c3").s("sawtooth").gain(0.55).attack(0.01).decay(0.1).sustain(0.8).release(0.3)',
    "triangle": 'note("c3").s("triangle").gain(0.55).attack(0.01).decay(0.1).sustain(0.8).release(0.3)',
}

video = Video(
    title="Lesson 02 · Sound Lab · Waveform Epicycles",
    duration=22,
    pattern="",
    audio=Audio(
        pattern_file="",
        voiceover_service="gtts",
        gain=-6.0,
    ),
)

scene = Scene(
    name="waveform_epicycles",
    duration=22,
    voiceover=(
        "Every complex tone starts as pure circles. "
        "A single sine wave is one clean rotation. "
        "Add the odd harmonics and the wave snaps toward a square. "
        "Let every harmonic join in and the shape leans into a sawtooth. "
        "Soften those harmonics and the wave relaxes into a triangle. "
        "Different mixtures of circles create different timbres."
    ),
    audio=[
        video.audio.play(
            pattern=PATTERNS["sine"],
            pattern_mode="js",
            sync_with="voiceover_start",
            pattern_cps=0.3,
            start_after=2.0,
            duration=2.6,
            fade_out=0.3,
            pattern_cycles=2,
        ),
        video.audio.play(
            pattern=PATTERNS["square"],
            pattern_mode="js",
            sync_with="voiceover_start",
            pattern_cps=0.3,
            start_after=6.0,
            duration=2.6,
            fade_out=0.3,
            pattern_cycles=2,
        ),
        video.audio.play(
            pattern=PATTERNS["sawtooth"],
            pattern_mode="js",
            sync_with="voiceover_start",
            pattern_cps=0.3,
            start_after=10.0,
            duration=2.6,
            fade_out=0.3,
            pattern_cycles=2,
        ),
        video.audio.play(
            pattern=PATTERNS["triangle"],
            pattern_mode="js",
            sync_with="voiceover_start",
            pattern_cps=0.3,
            start_after=14.0,
            duration=2.6,
            fade_out=0.3,
            pattern_cycles=2,
        ),
    ],
    visuals=[
        Write(
            target=Title(
                text="Timbre from Rotations",
                font_size=Typography.SECTION,
                color="#58C4DD",
                ref_name="epicycle_title",
            ),
            duration=1.0,
        ),
        FadeIn(
            target=EpicycleWaveDemo(
                harmonics=build_sine_harmonics(5),
                timbre_label="Sine Timbre",
                ref_name="epicycle_demo",
            ),
            duration=1.0,
        ),
        Animate(
            target=EpicycleWaveDemo(ref_name="epicycle_demo", harmonics=[]),
            params={"action": "spin"},
            duration=2.6,
        ),
        Animate(
            target=EpicycleWaveDemo(ref_name="epicycle_demo", harmonics=[]),
            params={
                "action": "transition",
                "harmonics": build_square_harmonics(5),
                "label": "Square Timbre",
            },
            duration=0.9,
        ),
        Animate(
            target=EpicycleWaveDemo(ref_name="epicycle_demo", harmonics=[]),
            params={"action": "spin"},
            duration=2.6,
        ),
        Animate(
            target=EpicycleWaveDemo(ref_name="epicycle_demo", harmonics=[]),
            params={
                "action": "transition",
                "harmonics": build_sawtooth_harmonics(5),
                "label": "Sawtooth Timbre",
            },
            duration=0.9,
        ),
        Animate(
            target=EpicycleWaveDemo(ref_name="epicycle_demo", harmonics=[]),
            params={"action": "spin"},
            duration=2.6,
        ),
        Animate(
            target=EpicycleWaveDemo(ref_name="epicycle_demo", harmonics=[]),
            params={
                "action": "transition",
                "harmonics": build_triangle_harmonics(5),
                "label": "Triangle Timbre",
            },
            duration=0.9,
        ),
        Animate(
            target=EpicycleWaveDemo(ref_name="epicycle_demo", harmonics=[]),
            params={"action": "spin"},
            duration=2.6,
        ),
        FadeOut(target="epicycle_title", duration=0.6),
    ],
)

video.scenes = [scene]


class Lesson02WaveformEpicyclesScene(DeclarativeScene):
    """Declarative scene for waveform epicycle demo."""

    video = video
