"""Declarative runtime spec for Appendix: Spiral of Fifths."""

import sys
from pathlib import Path
from math import pi

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from anim.tuning_helpers import PURE_COLOR, ET_COLOR, NOTE_COLOR, COMMA_COLOR
from anim.video_dsl import (
    Audio,
    DeclarativeThreeDScene,
    Scene,
    Video,
    Write,
    Create,
    FadeIn,
    FadeOut,
    Animate,
)
from anim.video_dsl.components import (
    FixedLabelText,
    FixedMathTex,
    SpiralGuideCircle,
    SpiralNoteLabels2D,
    SpiralRig,
    CameraMove,
)

SPIRAL_RADIUS = 2.5
HEIGHT_PER_STEP = 0.18
NUM_STEPS = 12

video = Video(
    title="Appendix · The Spiral of Fifths",
    duration=75,
    pattern="",
    audio=Audio(pattern_file="", voiceover_service="gtts", gain=-6.0),
)

video.scenes = [
    Scene(
        name="intro",
        duration=12,
        voiceover="",
        visuals=[
            Animate(
                target=CameraMove(phi=0.0, theta=-pi / 2),
                duration=0.1,
                params={"action": "set"},
            ),
            Write(
                target=FixedLabelText(
                    text="The Circle of Fifths",
                    font_size=44,
                    color="#4A90E2",
                    position="UP",
                    ref_name="title",
                ),
                duration=1.0,
            ),
            Create(
                target=SpiralGuideCircle(
                    radius=SPIRAL_RADIUS,
                    ref_name="guide_circle",
                ),
                duration=1.0,
            ),
            FadeIn(
                target=SpiralNoteLabels2D(
                    radius=SPIRAL_RADIUS,
                    font_size=20,
                    color=str(NOTE_COLOR),
                    ref_name="labels_2d",
                ),
                duration=2.0,
            ),
            FadeIn(
                target=FixedLabelText(
                    text="If we stack 12 perfect fifths, do we get back to where we started?",
                    font_size=22,
                    color="#AAAAAA",
                    position="DOWN",
                    ref_name="subtitle",
                ),
                duration=0.8,
            ),
            FadeOut(target="subtitle", duration=0.6),
            FadeOut(target="labels_2d", duration=0.8),
            FadeOut(target="guide_circle", duration=0.8),
        ],
        transitions={"out": False},
    ),
    Scene(
        name="build_spiral",
        duration=23,
        voiceover="",
        visuals=[
            Create(
                target=SpiralRig(
                    radius=SPIRAL_RADIUS,
                    height_per_step=HEIGHT_PER_STEP,
                    num_steps=NUM_STEPS,
                    ref_name="spiral",
                ),
                duration=0.1,
            ),
            Animate(
                target=SpiralRig(ref_name="spiral"),
                duration=12,
                params={"action": "build_spiral"},
            ),
        ],
        transitions={"out": False},
    ),
    Scene(
        name="reveal",
        duration=15,
        voiceover="",
        visuals=[
            FadeOut(target="title", duration=0.5),
            FadeIn(
                target=FixedLabelText(
                    text="But look from the side...",
                    font_size=28,
                    color="#FFD166",
                    position="UP",
                    ref_name="reveal_text",
                ),
                duration=0.5,
            ),
            Animate(
                target=CameraMove(phi=65 * pi / 180, theta=-60 * pi / 180, run_time=4.0),
                duration=4.0,
                params={"action": "move"},
            ),
            Animate(
                target=CameraMove(theta=-120 * pi / 180, run_time=4.0),
                duration=4.0,
                params={"action": "move"},
            ),
            FadeOut(target="reveal_text", duration=0.5),
        ],
        transitions={"out": False},
    ),
    Scene(
        name="gap",
        duration=15,
        voiceover="",
        visuals=[
            Animate(
                target=CameraMove(phi=45 * pi / 180, theta=-90 * pi / 180, run_time=2.0),
                duration=2.0,
                params={"action": "move"},
            ),
            Animate(
                target=SpiralRig(ref_name="spiral"),
                duration=1.0,
                params={"action": "show_gap"},
            ),
            Write(
                target=FixedLabelText(
                    text="Pythagorean Comma",
                    font_size=32,
                    color=str(COMMA_COLOR),
                    position="UP",
                    ref_name="gap_label",
                ),
                duration=0.8,
            ),
            Write(
                target=FixedMathTex(
                    text=r"\left(\frac{3}{2}\right)^{12} \approx 129.746",
                    font_size=30,
                    color=str(PURE_COLOR),
                    shift=(1.0, -2.2, 0.0),
                    ref_name="math_1",
                ),
                duration=0.8,
            ),
            Write(
                target=FixedMathTex(
                    text=r"2^{7} = 128.000",
                    font_size=30,
                    color=str(ET_COLOR),
                    shift=(1.0, -2.8, 0.0),
                    ref_name="math_2",
                ),
                duration=0.8,
            ),
            Write(
                target=FixedMathTex(
                    text=r"\text{Ratio} = 1.01364\;\text{(23.5 cents)}",
                    font_size=28,
                    color=str(COMMA_COLOR),
                    shift=(1.0, -3.4, 0.0),
                    ref_name="math_3",
                ),
                duration=0.8,
            ),
        ],
        transitions={"out": False},
    ),
    Scene(
        name="compress",
        duration=10,
        voiceover="",
        visuals=[
            FadeOut(target="gap_label", duration=0.5),
            FadeOut(target="math_1", duration=0.5),
            FadeOut(target="math_2", duration=0.5),
            FadeOut(target="math_3", duration=0.5),
            Animate(
                target=CameraMove(phi=0.0, theta=-pi / 2, run_time=2.0),
                duration=2.0,
                params={"action": "move"},
            ),
            Animate(
                target=SpiralRig(ref_name="spiral"),
                duration=3.0,
                params={"action": "compress"},
            ),
            Create(
                target=SpiralGuideCircle(
                    radius=SPIRAL_RADIUS,
                    color=str(ET_COLOR),
                    stroke_width=3,
                    stroke_opacity=0.8,
                    ref_name="closed_circle",
                ),
                duration=1.0,
            ),
            Write(
                target=FixedLabelText(
                    text="Equal Temperament: a closed circle\nwhere every note is slightly \"wrong\"",
                    font_size=26,
                    color="#FFD166",
                    position="DOWN",
                    ref_name="final_text",
                ),
                duration=1.2,
            ),
        ],
    ),
]


class LessonAppendixTuningSpiral(DeclarativeThreeDScene):
    video = video
