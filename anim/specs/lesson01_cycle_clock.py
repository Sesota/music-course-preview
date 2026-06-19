"""Declarative runtime spec for Lesson 01's Cycle Clock animation."""

import sys
from pathlib import Path

from animation_constants import CycleClockLayout, Typography
from video_dsl import (
    Animate,
    Audio,
    Create,
    DeclarativeScene,
    FadeIn,
    FadeOut,
    Scene,
    Video,
    Write,
)
from video_dsl.components import (
    ClockHand,
    ClockHandRotation,
    CpsAnnotation,
    CycleClockFace,
    CycleCounter,
    CycleRotationLoop,
    Subtitle,
    Title,
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


video = Video(
    title="Lesson 01 · Cycle Clock",
    duration=42,
    pattern="",
    audio=Audio(
        pattern_file="lesson01_reference_pattern.wav",
        voiceover_service="gtts",
        gain=-8.0,
    ),
)

video.scenes = [
    Scene(
        name="intro",
        duration=6,
        voiceover="In Strudel, a cycle is the basic unit of time. Think of it like one rotation around a clock.",
        visuals=[
            Write(
                target=Title(
                    text="What is a Cycle?",
                    font_size=Typography.TITLE,
                    color="#58C4DD",
                    ref_name="cycle_title",
                ),
                duration=1.0,
            ),
            Write(
                target=Subtitle(
                    text="Strudel's Basic Time Unit",
                    color="#BBBBBB",
                    ref_name="cycle_subtitle",
                ),
                duration=1.0,
            ),
            FadeOut(target="cycle_title", duration=0.6),
            FadeOut(target="cycle_subtitle", duration=0.6),
        ],
    ),
    Scene(
        name="clock_face",
        duration=7,
        voiceover="Let's visualize a cycle as a clock. We divide it into beats, typically four beats per cycle.",
        visuals=[
            Create(
                target=CycleClockFace(
                    label_names=("Beat 1", "Beat 2", "Beat 3", "Beat 4"),
                    label_margin=0.5,
                    ref_name="cycle_face",
                ),
                duration=2.5,
            ),
        ],
    ),
    Scene(
        name="rotation_explanation",
        duration=5,
        voiceover="One complete rotation around the clock equals one cycle.",
        visuals=[
            Write(
                target=Title(
                    text="One rotation = One cycle",
                    font_size=Typography.EXPLANATION,
                    color="#4CAF50",
                    position="DOWN",
                    ref_name="cycle_explanation",
                ),
                duration=1.0,
            )
        ],
    ),
    Scene(
        name="hand_sweep",
        duration=6,
        voiceover="Watch as the hand sweeps around, completing one full cycle. Everything in Strudel happens within these cycles.",
        visuals=[
            FadeIn(
                target=ClockHand(
                    length=CycleClockLayout.HAND_LENGTH,
                    color="#FF7E5F",
                    ref_name="cycle_hand",
                ),
                duration=0.5,
            ),
            Animate(
                target=ClockHandRotation(
                    hand_ref="cycle_hand",
                    rotations=1.0,
                ),
                duration=4.0,
            ),
        ],
    ),
    Scene(
        name="cycle_repeats",
        duration=9,
        voiceover="Cycles repeat continuously. Your patterns loop over and over, each time completing one cycle.",
        visuals=[
            FadeIn(
                target=CycleCounter(
                    initial_value=1,
                    ref_name="cycle_counter",
                ),
                duration=0.6,
            ),
            Animate(
                target=CycleRotationLoop(
                    hand_ref="cycle_hand",
                    counter_ref="cycle_counter",
                    cycles=3,
                    cycle_duration=2.0,
                ),
                duration=6.0,
            ),
        ],
    ),
    Scene(
        name="transition",
        duration=3,
        voiceover="",
        visuals=[
            FadeOut(target="cycle_counter", duration=0.5),
            FadeOut(target="cycle_hand", duration=0.5),
        ],
    ),
    Scene(
        name="cps_text",
        duration=6,
        voiceover="You control tempo with CPS, or cycles per second. For example, exactly one CPS means one full cycle every second.",
        visuals=[
            Create(
                target=CpsAnnotation(
                    ref_name="cps_annotation",
                    position="LEFT",
                    buff=0.8,
                    offset=(-1.6, -0.5, 0.0),
                    setcps_text="setcps(1.0)",
                    cps_text="= 1 cycle per second",
                    cycle_duration_text="= One cycle every 1.00 seconds",
                ),
                duration=1.5,
            ),
        ],
    ),
    Scene(
        name="cps_demo",
        duration=7,
        voiceover="Let's see what one cycle per second looks like. Notice the steady rhythm as the hand rotates.",
        visuals=[
            FadeIn(
                target=ClockHand(
                    length=CycleClockLayout.CPS_HAND_LENGTH,
                    color="#66BB6A",
                    ref_name="cps_hand",
                ),
                duration=0.5,
            ),
            Animate(
                target=CycleRotationLoop(
                    hand_ref="cps_hand",
                    cycles=3,
                    cycle_duration=1.0,
                ),
                duration=3.0,
            ),
        ],
    ),
    Scene(
        name="wrap",
        duration=3,
        voiceover="",
        visuals=[
            FadeOut(target="cps_hand", duration=0.6),
            FadeOut(target="cps_annotation", duration=0.6),
            FadeOut(target="cycle_explanation", duration=0.6),
            FadeOut(target="cycle_face", duration=0.6),
        ],
    ),
]


class Lesson01CycleClockScene(DeclarativeScene):
    """Runtime Manim scene that executes the declarative spec for the cycle clock."""

    video = video
