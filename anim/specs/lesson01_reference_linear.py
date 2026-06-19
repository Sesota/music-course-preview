"""Declarative runtime spec for Lesson 01's linear reference animation."""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from animation_constants import AudioLevels, ReferencePattern, Typography
from pattern_utils import PatternParser, extract_pattern_metadata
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
    LayerDotReveal,
    LayerLabels,
    LinearTimeline,
    PlayheadSweep,
    ScaleReference,
    Subtitle,
    Title,
)
from video_dsl.timing import sequential_duration

PATTERN = ReferencePattern.MINI_NOTATION
METADATA = extract_pattern_metadata(PATTERN)
LAYER_COUNT = METADATA.layer_count
LAYER_TEXT = "layer" if LAYER_COUNT == 1 else "layers"
EVENTS = PatternParser.parse_mini_notation(PATTERN)
UNIQUE_POSITIONS = sorted({round(time_pos, 3) for _, time_pos, _ in EVENTS})
PLAYHEAD_DURATION = 4.0
PLAYHEAD_CREATE_DURATION = 0.3
LAYER_AUDIO_CYCLES = 6


def describe_layers() -> str:
    descriptors = []
    for name, count in zip(METADATA.instrument_names, METADATA.events_per_layer):
        if count == 0:
            continue
        label = name.capitalize()
        if not label.endswith("s") and count != 1:
            label = f"{label}s"
        descriptors.append(f"{count} {label}")

    if not descriptors:
        return "This cycle is silent."
    if len(descriptors) == 1:
        return f"{descriptors[0]} stretch across the whole cycle."
    return f"{', '.join(descriptors[:-1])}, and {descriptors[-1]} layer the groove."


video = Video(
    title="Lesson 01 · Reference Pattern (Linear)",
    duration=26,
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
        voiceover="Let's visualize our first complete drum pattern.",
        visuals=[
            Write(
                target=Title(
                    text="The Reference Pattern",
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
        name="timeline_setup",
        duration=6,
        voiceover=f"Here's a timeline divided into one cycle with {LAYER_COUNT} {LAYER_TEXT}.",
        visuals=[
            Create(
                target=LinearTimeline(
                    pattern=PATTERN,
                    width=ReferencePattern.TIMELINE_WIDTH,
                    height=ReferencePattern.TIMELINE_HEIGHT,
                    ref_name="timeline",
                ),
                duration=2.0,
            ),
        ],
    ),
    Scene(
        name="layer_overview",
        duration=9,
        voiceover=f"{describe_layers()} Listen as each part fades in and locks to the same cycle.",
        visuals=[
            FadeIn(
                target=LayerLabels(
                    pattern=PATTERN,
                    timeline_ref="timeline",
                    height=ReferencePattern.TIMELINE_HEIGHT,
                    ref_name="timeline_labels",
                ),
                duration=0.6,
            ),
            Animate(
                target=LayerDotReveal(
                    pattern=PATTERN,
                    dots_ref="timeline_dots",
                    height=ReferencePattern.TIMELINE_HEIGHT,
                    play_audio_stems=True,
                    audio_cycles=LAYER_AUDIO_CYCLES,
                    audio_sequence_mode="cumulative",
                ),
                duration=4.8,
            ),
        ],
    ),
    Scene(
        name="playhead_intro",
        duration=4,
        voiceover=f"Watch as all {LAYER_COUNT} {LAYER_TEXT} complete in the same amount of time.",
        visuals=[
            FadeIn(
                target=PlayheadSweep(
                    mode="linear",
                    action="create",
                    ref_name="linear_playhead",
                    linear_width=ReferencePattern.LINEAR_PLAYHEAD_WIDTH,
                    linear_height=ReferencePattern.LINEAR_PLAYHEAD_HEIGHT,
                ),
                duration=PLAYHEAD_CREATE_DURATION,
            ),
        ],
    ),
    Scene(
        name="playhead_sweep",
        duration=PLAYHEAD_DURATION + 1,
        voiceover="",
        audio=[
            video.audio.play(
                start_after=sequential_duration(PLAYHEAD_CREATE_DURATION),
                fade_out=0.3,
                duration=PLAYHEAD_DURATION,
                pattern=video.pattern,
            )
        ],
        visuals=[
            Animate(
                target=PlayheadSweep(
                    mode="linear",
                    action="sweep",
                    playhead_ref="linear_playhead",
                    timeline_ref="timeline",
                    dots_ref="timeline_dots",
                    pattern=PATTERN,
                ),
                duration=PLAYHEAD_DURATION,
            ),
        ],
    ),
    Scene(
        name="wrap_up",
        duration=4,
        voiceover="This is how your code becomes rhythm.",
        visuals=[
            FadeOut(target="linear_playhead", duration=0.6),
            Animate(
                target=ScaleReference(target_ref="timeline", scale=1.08),
                duration=1.0,
            ),
        ],
    ),
]


class Lesson01ReferenceLinearScene(DeclarativeScene):
    """Runtime Manim scene that executes the declarative spec for the linear view."""

    video = video