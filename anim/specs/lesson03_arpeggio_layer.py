"""Declarative runtime spec for Lesson 03 Step 07: Arpeggio Layer."""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from anim.animation_constants import Typography
from anim.video_dsl import Audio, DeclarativeScene, Scene, Video, Write
from anim.video_dsl.components import CodeBlock, LayerStack, Subtitle, Title

video = Video(
    title="Lesson 03 · Harmony · Step 07: Arpeggio Layer",
    duration=20,
    pattern="",
    audio=Audio(
        pattern_file="",
        voiceover_service="gtts",
        gain=-6.0,
    ),
)

video.scenes = [
    Scene(
        name="arpeggio",
        duration=20,
        voiceover="Arpeggios repeat chord tones in motion, adding sparkle above the pad and bass.",
        audio=[
            video.audio.play(
                pattern='stack(stack(note("<0 4 5 3>").s("sine").gain(0.25), note("<2 6 0 5>").s("sine").gain(0.25), note("<4 1 2 0>").s("sine").gain(0.25)).room(0.5).slow(2), note("<0 2 4 2 0 2 4 6> <4 6 1 6 4 6 1 3> <5 0 2 0 5 0 2 4> <3 5 0 5 3 5 0 2>").scale("C:major").s("triangle").gain(0.5).cutoff(2500).pan(sine.range(0.3, 0.7).slow(4)), note("<0!4> <4!4> <5!4> <3!4>").s("sine").add(-12).gain(0.6).cutoff(800).slow(2)).scale("C:major")',
                pattern_mode="js",
                sync_with="voiceover_end",
                pattern_cps=0.55,
                start_after=2.0,
                fade_out=0.3,
                duration=14.0,
                pattern_cycles=4,
            ),
        ],
        visuals=[
            Write(
                target=Title(
                    text="Arpeggio Layer",
                    font_size=Typography.SECTION,
                    color="#58C4DD",
                    ref_name="arp_title",
                ),
                duration=1.2,
            ),
            Write(
                target=Subtitle(
                    text="Fast chord tones add motion",
                    color="#AAAAAA",
                    ref_name="arp_subtitle",
                ),
                duration=0.8,
            ),
            Write(
                target=LayerStack(
                    layers=[
                        ("Pad", "#58C4DD"),
                        ("Arp", "#FFFF00"),
                        ("Bass", "#FF6B6B"),
                    ],
                    width=7.5,
                    layer_height=0.9,
                    ref_name="arp_layers",
                    layout_role="main",
                ),
                duration=1.6,
            ),
            Write(
                target=CodeBlock(
                    code='note("<0 2 4 2 0 2 4 6> ...")\n  .s("triangle")\n  .pan(sine.range(0.3, 0.7).slow(4))',
                    font_size=18,
                    position="DOWN",
                    ref_name="arp_code",
                ),
                duration=1.6,
            ),
        ],
    ),
]


class Lesson03ArpeggioLayerScene(DeclarativeScene):
    """Runtime wrapper for lesson03_arpeggio_layer spec."""

    video = video
