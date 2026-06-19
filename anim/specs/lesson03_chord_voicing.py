"""Declarative runtime spec for Lesson 03 Step 08: Chord Voicing."""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from anim.animation_constants import Typography
from anim.video_dsl import Audio, DeclarativeScene, Scene, Video, Write
from anim.video_dsl.components import CodeBlock, LayerStack, Subtitle, Title

video = Video(
    title="Lesson 03 · Harmony · Step 08: Chord Voicing",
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
        name="voicing",
        duration=18,
        voiceover="Closed voicings keep notes tight. Open voicings spread notes across octaves.",
        audio=[
            video.audio.play(
                pattern='stack(stack(note("<0>").s("sine").gain(0.3), note("<2>").s("sine").gain(0.3), note("<4>").s("sine").gain(0.3)).scale("C:major").room(0.4), stack(note("<0>").s("sine").gain(0.3), note("<4>").s("sine").gain(0.3), note("<7>").s("sine").gain(0.3)).scale("C:major").room(0.4).late(2))',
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
                    text="Chord Voicing",
                    font_size=Typography.SECTION,
                    color="#58C4DD",
                    ref_name="voice_title",
                ),
                duration=1.2,
            ),
            Write(
                target=Subtitle(
                    text="Closed vs Open",
                    color="#AAAAAA",
                    ref_name="voice_subtitle",
                ),
                duration=0.8,
            ),
            Write(
                target=LayerStack(
                    layers=[
                        ("Closed", "#4CAF50"),
                        ("Open", "#FF6B6B"),
                    ],
                    width=7.5,
                    layer_height=0.9,
                    ref_name="voice_layers",
                    layout_role="main",
                ),
                duration=1.6,
            ),
            Write(
                target=CodeBlock(
                    code='stack(\n  closedChord,\n  openChord.late(2)\n)',
                    font_size=20,
                    position="DOWN",
                    ref_name="voice_code",
                ),
                duration=1.6,
            ),
        ],
    ),
]


class Lesson03ChordVoicingScene(DeclarativeScene):
    """Runtime wrapper for lesson03_chord_voicing spec."""

    video = video
