"""Declarative runtime spec for Lesson 01's circular reference animation."""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from animation_constants import AudioLevels, MorphView, ReferencePattern, Typography
from pattern_utils import extract_pattern_metadata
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
from video_dsl.timing import sequential_duration
from video_dsl.components import (
    CircularReferenceView,
    PlayheadSweep,
    RadialDotReveal,
    ScaleReference,
    Subtitle,
    Title,
)

PATTERN = ReferencePattern.MINI_NOTATION
METADATA = extract_pattern_metadata(PATTERN)
LAYER_NAMES = [name.capitalize() for name in METADATA.instrument_names if name]
PLAYHEAD_ROTATION_SECONDS = MorphView.ROTATION_SECONDS
CIRCLE_CREATE_DURATION = 2.0
RADIAL_REVEAL_DURATION = 5.0
PLAYHEAD_CREATE_DURATION = 0.3


def describe_rings() -> str:
    if not LAYER_NAMES:
        return "nothing playing yet"
    if len(LAYER_NAMES) == 1:
        return LAYER_NAMES[0]
    return f"{', '.join(LAYER_NAMES[:-1])}, and {LAYER_NAMES[-1]}"


video = Video(
    title="Lesson 01 · Reference Pattern (Circular)",
    duration=24,
    pattern=PATTERN,
    audio=Audio(
        pattern_file="lesson01_reference_pattern.wav",
        voiceover_service="gtts",
        gain=AudioLevels.REFERENCE_GAIN,
    ),
)

video.scenes = [
    Scene(
        name="intro",
        duration=5,
        voiceover="Now let's see the same pattern as a cycle - a continuous loop.",
        visuals=[
            Write(
                target=Title(
                    text="The Cycle View",
                    font_size=Typography.SECTION,
                    color="WHITE",
                    ref_name="intro_title",
                ),
                duration=1.0,
            ),
            Write(
                target=Subtitle(
                    text=f'"{PATTERN}"',
                    font_size=28,
                    ref_name="intro_subtitle",
                ),
                duration=1.0,
            ),
            FadeOut(target="intro_title", duration=0.6),
            FadeOut(target="intro_subtitle", duration=0.6),
        ],
    ),
    Scene(
        name="circle_layers",
        duration=10,
        voiceover=f"Each ring shows a layer: {describe_rings()}.",
        visuals=[
            Create(
                target=CircularReferenceView(
                    pattern=PATTERN,
                    ref_name="circle",
                ),
                duration=CIRCLE_CREATE_DURATION,
            ),
            Animate(
                target=RadialDotReveal(
                    pattern=PATTERN,
                    dots_ref="circle_dots",
                    play_audio_stems=True,
                    audio_cycles=6,
                    audio_start_offset=sequential_duration(CIRCLE_CREATE_DURATION),
                    audio_sequence_mode="cumulative",
                ),
                duration=RADIAL_REVEAL_DURATION,
            ),
        ],
    ),
    Scene(
        name="playhead_sweep",
        duration=PLAYHEAD_ROTATION_SECONDS + 3,
        voiceover="Watch the playhead sweep around. One rotation equals one cycle.",
        audio=[
            video.audio.play(
                start_after=sequential_duration(PLAYHEAD_CREATE_DURATION),
                fade_out=0.3,
                duration=PLAYHEAD_ROTATION_SECONDS,
                pattern=video.pattern,
            )
        ],
        visuals=[
            FadeIn(
                target=PlayheadSweep(
                    mode="circular",
                    action="create",
                    length=ReferencePattern.CIRCULAR_PLAYHEAD_LENGTH,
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
                    pattern=PATTERN,
                    rotations=1.0,
                ),
                duration=PLAYHEAD_ROTATION_SECONDS,
            ),
        ],
    ),
    Scene(
        name="wrap_up",
        duration=4,
        voiceover="That's one complete loop of the groove.",
        visuals=[
            FadeOut(target="circle_playhead", duration=0.6),
            Animate(
                target=ScaleReference(target_ref="circle", scale=1.05),
                duration=1.0,
            ),
        ],
    ),
]


class Lesson01ReferenceCircularScene(DeclarativeScene):
    """Runtime Manim scene that executes the declarative spec for the circular view."""

    video = video