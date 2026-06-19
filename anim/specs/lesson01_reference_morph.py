"""Declarative runtime spec for Lesson 01's linear-to-circular morph animation."""

import sys
from pathlib import Path

from manim import PI

# Ensure video_dsl package is importable when running via CLI
sys.path.insert(0, str(Path(__file__).parent.parent))

from animation_constants import MorphView, ReferencePattern
from video_dsl import (
    DeclarativeScene,
    Video,
    Scene,
    Audio,
    FadeIn,
    Animate,
    LinearTimeline,
    MorphTransition,
    PlayheadSweep,
    SideBySideComparison,
)
from video_dsl.timing import sequential_duration


PATTERN = ReferencePattern.MINI_NOTATION
PLAYHEAD_CREATE_DURATION = 0.3

video = Video(
    title="Lesson 01 · Linear to Circular Morph",
    duration=32,
    pattern=PATTERN,
    audio=Audio(
        pattern_file="lesson01_reference_pattern.wav",
        voiceover_service="gtts",
        gain=-6.0,
    ),
)

side_by_side_view = SideBySideComparison(
    pattern=video.pattern,
    circle_ref="circle",
    playhead_ref="circle_playhead",
    dots_ref="circle_dots",
    loop_count=MorphView.SIDE_BY_SIDE_LOOP_COUNT,
)
side_by_side_duration = MorphView.SIDE_BY_SIDE_DURATION * MorphView.SIDE_BY_SIDE_LOOP_COUNT

video.scenes = [
    Scene(
        name="intro_linear",
        duration=6,
        voiceover="These two views might look different, but they're showing the exact same thing.",
        visuals=[
            FadeIn(
                target=LinearTimeline(
                    pattern=video.pattern,
                    width=MorphView.TIMELINE_WIDTH,
                    height=MorphView.TIMELINE_HEIGHT,
                    ref_name="timeline",
                ),
                duration=1.2,
            ),
            FadeIn(target="timeline_dots", duration=1.2),
        ],
    ),
    Scene(
        name="morph_transformation",
        duration=9,
        voiceover="Watch what happens when the timeline wraps around.",
        visuals=[
            Animate(
                target=MorphTransition(
                    pattern=video.pattern,
                    timeline_ref="timeline",
                    dots_ref="timeline_dots",
                    ref_name="circle",
                ),
                duration=MorphView.ROTATION_SECONDS,
            ),
        ],
    ),
    Scene(
        name="complete_circle",
        duration=9,
        voiceover="",
        audio=[
            video.audio.play(
                start_after=sequential_duration(PLAYHEAD_CREATE_DURATION),
                fade_out=0.25,
                duration=MorphView.ROTATION_SECONDS,
                pattern=video.pattern,
            )
        ],
        visuals=[
            FadeIn(
                target=PlayheadSweep(
                    mode="circular",
                    action="create",
                    length=MorphView.PLAYHEAD_LENGTH,
                    start_angle=PI / 2,
                    ref_name="circle_playhead",
                ),
                duration=PLAYHEAD_CREATE_DURATION,
            ),
            Animate(
                target=PlayheadSweep(
                    mode="circular",
                    action="sweep",
                    playhead_ref="circle_playhead",
                    dots_ref="circle_dots",
                    pattern=video.pattern,
                    rotations=1.0,
                ),
                duration=MorphView.ROTATION_SECONDS,
            ),
        ],
    ),
    Scene(
        name="side_by_side",
        duration=8,
        voiceover="Same pattern, same timing, just different ways of seeing the loop.",
        audio=[
            video.audio.play(
                start_after=side_by_side_view.setup_duration,
                fade_out=0.3,
                duration=side_by_side_duration,
                pattern=video.pattern,
            )
        ],
        visuals=[
            Animate(
                target=side_by_side_view,
                duration=side_by_side_duration,
            ),
        ],
    ),
]


class Lesson01ReferenceMorphScene(DeclarativeScene):
    """Runtime Manim scene that executes the declarative spec."""

    video = video