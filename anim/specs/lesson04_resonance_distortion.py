"""Declarative runtime spec for Lesson 04 Step 03: Resonance & Distortion."""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from anim.animation_constants import Typography
from anim.video_dsl import Animate, Audio, DeclarativeScene, Scene, Video, Write
from anim.video_dsl.components import CodeBlock, Subtitle, Title, WaveformClippingDemo

video = Video(
    title="Lesson 04 · Sound Design · Step 03: Resonance & Distortion",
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
        name="resonance_distortion",
        duration=18,
        voiceover="Resonance boosts the cutoff point. Distortion adds grit and edge to the tone.",
        audio=[
            video.audio.play(
                pattern='note("0 2 4 5 7 5 4 2").scale("C:minor").s("sawtooth").cutoff(1200).resonance(5).shape(0.3).gain(0.55)',
                pattern_mode="js",
                sync_with="voiceover_end",
                pattern_cps=0.6,
                start_after=2.0,
                fade_out=0.3,
                duration=10.0,
                pattern_cycles=4,
            ),
        ],
        visuals=[
            Write(
                target=Title(
                    text="Resonance + Distortion",
                    font_size=Typography.SECTION,
                    color="#FF6B6B",
                    ref_name="dist_title",
                ),
                duration=1.2,
            ),
            Write(
                target=Subtitle(
                    text="Sharper and grittier tone",
                    color="#AAAAAA",
                    ref_name="dist_subtitle",
                ),
                duration=0.8,
            ),
            Write(
                target=WaveformClippingDemo(
                    action="create",
                    ref_name="dist_demo",
                    layout_role="main",
                ),
                duration=1.8,
            ),
            Animate(
                target=WaveformClippingDemo(
                    action="morph",
                    demo_ref="dist_demo",
                ),
                duration=4.0,
            ),
            Write(
                target=CodeBlock(
                    code='resonance(5)\nshape(0.3)',
                    font_size=22,
                    position="DOWN",
                    ref_name="dist_code",
                ),
                duration=1.4,
            ),
        ],
    ),
]


class Lesson04ResonanceDistortionScene(DeclarativeScene):
    """Runtime wrapper for lesson04_resonance_distortion spec."""

    video = video
