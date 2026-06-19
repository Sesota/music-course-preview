"""Declarative runtime spec for Lesson 03 Step 09: Extended Chords."""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from anim.animation_constants import Typography
from anim.video_dsl import Audio, DeclarativeScene, Scene, Video, Write
from anim.video_dsl.components import CodeBlock, LayerStack, Subtitle, Title

video = Video(
    title="Lesson 03 · Harmony · Step 09: Extended Chords",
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
        name="extended",
        duration=18,
        voiceover="Adding sevenths and ninths makes chords richer and more colorful.",
        audio=[
            video.audio.play(
                pattern='stack(stack(note("<0>").s("sine").gain(0.25), note("<2>").s("sine").gain(0.25), note("<4>").s("sine").gain(0.25)).scale("C:major").room(0.4), stack(note("<0>").s("sine").gain(0.25), note("<2>").s("sine").gain(0.25), note("<4>").s("sine").gain(0.25), note("<6>").s("sine").gain(0.2)).scale("C:major").room(0.4).late(2))',
                pattern_mode="js",
                sync_with="voiceover_end",
                pattern_cps=0.55,
                start_after=2.0,
                fade_out=0.3,
                duration=12.0,
                pattern_cycles=4,
            ),
        ],
        visuals=[
            Write(
                target=Title(
                    text="Extended Chords",
                    font_size=Typography.SECTION,
                    color="#58C4DD",
                    ref_name="ext_title",
                ),
                duration=1.2,
            ),
            Write(
                target=Subtitle(
                    text="Add the 7th for color",
                    color="#AAAAAA",
                    ref_name="ext_subtitle",
                ),
                duration=0.8,
            ),
            Write(
                target=LayerStack(
                    layers=[
                        ("Triad", "#58C4DD"),
                        ("Maj7", "#FFFF00"),
                    ],
                    width=7.0,
                    layer_height=0.9,
                    ref_name="ext_layers",
                    layout_role="main",
                ),
                duration=1.6,
            ),
            Write(
                target=CodeBlock(
                    code='note("<0 2 4 6>")\n  .scale("C:major")',
                    font_size=20,
                    position="DOWN",
                    ref_name="ext_code",
                ),
                duration=1.6,
            ),
        ],
    ),
]


class Lesson03ExtendedChordsScene(DeclarativeScene):
    """Runtime wrapper for lesson03_extended_chords spec."""

    video = video
