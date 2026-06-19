"""Declarative runtime spec for Lesson 01's stack() layering animation."""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from animation_constants import AudioLevels, ReferencePattern, Typography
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
    LayerRow,
    LinearTimeline,
    LayerLabels,
    LayerDotReveal,
    PlayheadSweep,
    Subtitle,
    Title,
    PatternText,
)

STACK_CODE = 'stack(\n  s("bd*4"),\n  s("~ sn ~ sn"),\n  s("hh*8")\n)'

video = Video(
    title="Lesson 01 · Layering with stack()",
    duration=72,
    pattern=ReferencePattern.MINI_NOTATION,
    audio=Audio(
        pattern_file="lesson01_reference_pattern.wav",
        voiceover_service="gtts",
        gain=AudioLevels.REFERENCE_GAIN,
    ),
)

video.scenes = [
    Scene(
        name="intro",
        duration=7,
        voiceover="To build a full groove we layer simple patterns together. Let's watch how stack brings kicks, snares, and hats onto the same stage.",
        visuals=[
            Write(
                target=Title(
                    text="Building Layers with stack()",
                    font_size=Typography.SECTION,
                    color="WHITE",
                    ref_name="stack_title",
                ),
                duration=1.2,
            ),
            Write(
                target=Subtitle(
                    text="Start simple · Add layers · Stack",
                    color="#BFBFBF",
                    ref_name="stack_subtitle",
                ),
                duration=1.0,
            ),
        ],
    ),
    Scene(
        name="kick_layer",
        duration=7,
        voiceover="Layer one is just s open paren bd star four close paren. Four kicks evenly fill the cycle.",
        visuals=[
            FadeIn(
                target=LayerRow(
                    label="Layer 1 · Kick",
                    code='s("bd*4")',
                    color="#FF6B6B",
                    divisions=4,
                    y_offset=1.2,
                    ref_name="kick_row",
                ),
                duration=1.0,
            ),
        ],
    ),
    Scene(
        name="snare_layer",
        duration=7,
        voiceover="Next we sprinkle snares on beats two and four with s tilde sn tilde sn.",
        visuals=[
            FadeIn(
                target=LayerRow(
                    label="Layer 2 · Snare",
                    code='s("~ sn ~ sn")',
                    color="#7AD66C",
                    divisions=4,
                    active_indices=[1, 3],
                    y_offset=0.0,
                    ref_name="snare_row",
                ),
                duration=1.0,
            ),
        ],
    ),
    Scene(
        name="hihat_layer",
        duration=8,
        voiceover="Finally we add a hi hat grid with s open quote hh star eight close quote to keep the pulse moving.",
        visuals=[
            FadeIn(
                target=LayerRow(
                    label="Layer 3 · Hi-hat",
                    code='s("hh*8")',
                    color="#FADB5F",
                    divisions=8,
                    y_offset=-1.2,
                    ref_name="hihat_row",
                ),
                duration=1.0,
            ),
        ],
    ),
    Scene(
        name="stack_code",
        duration=8,
        voiceover="stack wraps those rows and plays them together. Think of it as placing each pattern on its own lane inside one cycle.",
        visuals=[
            FadeOut(target="stack_title", duration=0.6),
            FadeOut(target="stack_subtitle", duration=0.6),
            FadeIn(
                target=PatternText(
                    text=STACK_CODE,
                    font_size=36,
                    color="WHITE",
                    ref_name="stack_code",
                ),
                duration=1.2,
            ),
        ],
    ),
    Scene(
        name="stack_cleanup",
        duration=4,
        voiceover="Let's fade out the separate lanes so we can focus on the combined groove.",
        visuals=[
            FadeOut(target="kick_row", duration=0.5),
            FadeOut(target="snare_row", duration=0.5),
            FadeOut(target="hihat_row", duration=0.5),
            FadeOut(target="stack_code", duration=0.5),
        ],
    ),
    Scene(
        name="timeline_setup",
        duration=7,
        voiceover="Here is one shared timeline for the stacked pattern.",
        visuals=[
            Create(
                target=LinearTimeline(
                    pattern=ReferencePattern.MINI_NOTATION,
                    width=ReferencePattern.TIMELINE_WIDTH,
                    height=ReferencePattern.TIMELINE_HEIGHT,
                    ref_name="stack_timeline",
                ),
                duration=1.6,
            ),
            FadeIn(
                target=LayerLabels(
                    pattern=ReferencePattern.MINI_NOTATION,
                    timeline_ref="stack_timeline",
                    height=ReferencePattern.TIMELINE_HEIGHT,
                    ref_name="stack_labels",
                ),
                duration=0.8,
            ),
        ],
    ),
    Scene(
        name="layer_build",
        duration=10,
        voiceover="Each layer fades in but they all loop over the same cycle length.",
        audio=[
            video.audio.play(
                start_after=0.0,
                fade_out=0.3,
                duration=7.0,
            )
        ],
        visuals=[
            Animate(
                target=LayerDotReveal(
                    pattern=ReferencePattern.MINI_NOTATION,
                    dots_ref="stack_timeline_dots",
                    height=ReferencePattern.TIMELINE_HEIGHT,
                    play_audio_stems=False,
                ),
                duration=7.0,
            ),
        ],
    ),
    Scene(
        name="playback",
        duration=14,
        voiceover="Once stacked, a single playhead keeps everything in sync—kicks, snares, and hats finish the cycle together.",
        audio=[
            video.audio.play(
                start_after=0.0,
                fade_out=0.3,
                duration=10.0,
            )
        ],
        visuals=[
            FadeIn(
                target=PlayheadSweep(
                    mode="linear",
                    action="create",
                    ref_name="stack_playhead",
                    linear_height=ReferencePattern.LINEAR_PLAYHEAD_HEIGHT,
                    linear_width=ReferencePattern.LINEAR_PLAYHEAD_WIDTH,
                ),
                duration=0.4,
            ),
            Animate(
                target=PlayheadSweep(
                    mode="linear",
                    action="sweep",
                    playhead_ref="stack_playhead",
                    timeline_ref="stack_timeline",
                    dots_ref="stack_timeline_dots",
                    pattern=ReferencePattern.MINI_NOTATION,
                ),
                duration=10.0,
            ),
            FadeOut(target="stack_playhead", duration=0.6),
            FadeOut(target="stack_labels", duration=0.6),
            FadeOut(target="stack_timeline", duration=0.6),
        ],
    ),
]


class Lesson01StackLayersScene(DeclarativeScene):
    """Runtime Manim scene that executes the stack layering declarative spec."""

    video = video
