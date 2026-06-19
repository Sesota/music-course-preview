"""Declarative runtime spec for Lesson 03 Step 03: Pad Chords."""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from anim.animation_constants import Typography
from anim.video_dsl import Audio, DeclarativeScene, Scene, Video, Write
from anim.video_dsl.components import CodeBlock, LayerStack, Subtitle, Title

video = Video(
    title="Lesson 03 · Harmony · Step 03: Pad Chords",
    duration=15,
    pattern="",
    audio=Audio(
        pattern_file="",
        voiceover_service="gtts",
        gain=-6.0,
    ),
)

video.scenes = [
    Scene(
        name="pad_chord",
        duration=15,
        voiceover="Stacking single notes creates a lush pad chord that holds all tones together.",
        audio=[
            video.audio.play(
                pattern='stack(note("0").s("sine").gain(0.4), note("2").s("sine").gain(0.4), note("4").s("sine").gain(0.4)).scale("C:major").room(0.4)',
                pattern_mode="js",
                sync_with="voiceover_end",
                pattern_cps=0.5,
                start_after=2.0,
                fade_out=0.3,
                duration=8.0,
                pattern_cycles=2,
            ),
        ],
        visuals=[
            Write(
                target=Title(
                    text="Pad Chord",
                    font_size=Typography.SECTION,
                    color="#58C4DD",
                    ref_name="pad_title",
                ),
                duration=1.2,
            ),
            Write(
                target=Subtitle(
                    text="Stack notes to hold a chord",
                    color="#AAAAAA",
                    ref_name="pad_subtitle",
                ),
                duration=0.8,
            ),
            Write(
                target=LayerStack(
                    layers=[
                        ("Note 0", "#58C4DD"),
                        ("Note 2", "#4CAF50"),
                        ("Note 4", "#FFFF00"),
                    ],
                    width=7.5,
                    layer_height=0.9,
                    ref_name="pad_layers",
                    layout_role="main",
                ),
                duration=1.8,
            ),
            Write(
                target=CodeBlock(
                    code='stack(\n  note("0"),\n  note("2"),\n  note("4")\n)\n  .scale("C:major")\n  .room(0.4)',
                    font_size=20,
                    position="DOWN",
                    ref_name="pad_code",
                ),
                duration=1.6,
            ),
        ],
    ),
]


class Lesson03PadChordScene(DeclarativeScene):
    """Runtime wrapper for lesson03_pad_chord spec."""

    video = video
