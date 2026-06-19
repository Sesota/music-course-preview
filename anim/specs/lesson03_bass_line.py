"""Declarative runtime spec for Lesson 03 Step 05: Adding a Bass Line."""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from anim.animation_constants import Typography
from anim.video_dsl import Audio, DeclarativeScene, Scene, Video, Write
from anim.video_dsl.components import CodeBlock, LayerStack, Subtitle, Title

video = Video(
    title="Lesson 03 · Harmony · Step 05: Bass Line",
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
        name="bass_line",
        duration=18,
        voiceover="A bass line anchors the chords. Root notes in the low octave make the harmony feel solid.",
        audio=[
            video.audio.play(
                pattern='stack(stack(note("<0 4 5 3>").s("sine").gain(0.3), note("<2 6 0 5>").s("sine").gain(0.3), note("<4 1 2 0>").s("sine").gain(0.3)).room(0.4).slow(2), note("<0 4 5 3>").s("sine").add(-24).gain(0.6).cutoff(800).slow(2)).scale("C:major")',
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
                    text="Add a Bass Line",
                    font_size=Typography.SECTION,
                    color="#58C4DD",
                    ref_name="bass_title",
                ),
                duration=1.2,
            ),
            Write(
                target=Subtitle(
                    text="Low roots reinforce the chords",
                    color="#AAAAAA",
                    ref_name="bass_subtitle",
                ),
                duration=0.8,
            ),
            Write(
                target=LayerStack(
                    layers=[
                        ("Pad", "#58C4DD"),
                        ("Bass", "#FF6B6B"),
                    ],
                    width=7.5,
                    layer_height=0.9,
                    ref_name="bass_layers",
                    layout_role="main",
                ),
                duration=1.6,
            ),
            Write(
                target=CodeBlock(
                    code='stack(\n  pad.slow(2),\n  note("<0 4 5 3>")\n    .add(-24)\n    .cutoff(800)\n    .slow(2)\n)\n  .scale("C:major")',
                    font_size=19,
                    position="DOWN",
                    ref_name="bass_code",
                ),
                duration=1.6,
            ),
        ],
    ),
]


class Lesson03BassLineScene(DeclarativeScene):
    """Runtime wrapper for lesson03_bass_line spec."""

    video = video
