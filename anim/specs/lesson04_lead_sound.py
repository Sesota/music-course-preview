"""Declarative runtime spec for Lesson 04 Step 07: Lead Sound."""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from anim.animation_constants import Typography
from anim.video_dsl import Audio, DeclarativeScene, Scene, Video, Write
from anim.video_dsl.components import CodeBlock, Subtitle, Title, WaveformClippingDemo

video = Video(
    title="Lesson 04 · Sound Design · Step 07: Lead Sound",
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
        name="lead_sound",
        duration=18,
        voiceover="Leads need brightness and bite. Higher cutoff and light distortion help them cut through.",
        audio=[
            video.audio.play(
                pattern='note("0 2 4 7 9 7 5 4").scale("C:dorian").s("sawtooth").cutoff(2500).resonance(3).shape(0.15).room(0.2).gain(0.55)',
                pattern_mode="js",
                sync_with="voiceover_end",
                pattern_cps=0.7,
                start_after=2.0,
                fade_out=0.3,
                duration=10.0,
                pattern_cycles=4,
            ),
        ],
        visuals=[
            Write(
                target=Title(
                    text="Lead Sound",
                    font_size=Typography.SECTION,
                    color="#FF6B6B",
                    ref_name="lead_title",
                ),
                duration=1.2,
            ),
            Write(
                target=Subtitle(
                    text="Bright + a touch of grit",
                    color="#AAAAAA",
                    ref_name="lead_subtitle",
                ),
                duration=0.8,
            ),
            Write(
                target=WaveformClippingDemo(
                    action="create",
                    ref_name="lead_demo",
                    layout_role="main",
                ),
                duration=1.8,
            ),
            Write(
                target=CodeBlock(
                    code='cutoff(2500)\nresonance(3)\nshape(0.15)',
                    font_size=20,
                    position="DOWN",
                    ref_name="lead_code",
                ),
                duration=1.6,
            ),
        ],
    ),
]


class Lesson04LeadSoundScene(DeclarativeScene):
    """Runtime wrapper for lesson04_lead_sound spec."""

    video = video
