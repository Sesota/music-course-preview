"""Declarative runtime spec for Lesson 04 Step 05: Pad Layering."""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from anim.animation_constants import Typography
from anim.video_dsl import Audio, DeclarativeScene, Scene, Video, Write
from anim.video_dsl.components import CodeBlock, LayerStack, Subtitle, Title

video = Video(
    title="Lesson 04 · Sound Design · Step 05: Pad Layering",
    duration=18,
    pattern="",
    audio=Audio(
        pattern_file="",
        voiceover_service="gtts",
        gain=-6.0,
    ),
)

video.scenes = [
    Scene(
        name="pad_layering",
        duration=18,
        voiceover="Pads use multiple layers. Each waveform adds a different texture to the chord.",
        audio=[
            video.audio.play(
                pattern='stack(note("0 2 4").s("sine").gain(0.3).room(0.5), note("0 2 4").s("triangle").gain(0.22).cutoff(1800).room(0.5), note("7 5 4 2").s("sawtooth").gain(0.18).cutoff(900).slow(2)).scale("C:major").slow(2)',
                pattern_mode="js",
                sync_with="voiceover_end",
                pattern_cps=0.5,
                start_after=2.0,
                fade_out=0.3,
                duration=12.0,
                pattern_cycles=4,
            ),
        ],
        visuals=[
            Write(
                target=Title(
                    text="Layered Pad",
                    font_size=Typography.SECTION,
                    color="#58C4DD",
                    ref_name="pad_title",
                ),
                duration=1.2,
            ),
            Write(
                target=Subtitle(
                    text="Blend waveforms together",
                    color="#AAAAAA",
                    ref_name="pad_subtitle",
                ),
                duration=0.8,
            ),
            Write(
                target=LayerStack(
                    layers=[
                        ("Sine body", "#58C4DD"),
                        ("Triangle warmth", "#4CAF50"),
                        ("Saw edge", "#FF6B6B"),
                    ],
                    width=7.8,
                    layer_height=0.9,
                    ref_name="pad_layers",
                    layout_role="main",
                ),
                duration=1.8,
            ),
            Write(
                target=CodeBlock(
                    code='stack(\n  sine_layer,\n  triangle_layer,\n  saw_layer\n)\n  .slow(2)',
                    font_size=20,
                    position="DOWN",
                    ref_name="pad_code",
                ),
                duration=1.6,
            ),
        ],
    ),
]


class Lesson04PadLayeringScene(DeclarativeScene):
    """Runtime wrapper for lesson04_pad_layering spec."""

    video = video
