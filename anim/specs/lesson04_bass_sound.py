"""Declarative runtime spec for Lesson 04 Step 06: Bass Sound."""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from anim.animation_constants import Typography
from anim.video_dsl import Audio, DeclarativeScene, Scene, Video, Write
from anim.video_dsl.components import CodeBlock, Subtitle, Title, FrequencySpectrum

video = Video(
    title="Lesson 04 · Sound Design · Step 06: Bass Sound",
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
        name="bass_sound",
        duration=18,
        voiceover="Bass sounds focus on low frequencies. Square waves and low cutoff keep it warm.",
        audio=[
            video.audio.play(
                pattern='note("<0 0 5 0>").scale("C:minor").s("square").add(-12).cutoff(700).resonance(2).shape(0.2).gain(0.7).slow(2)',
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
                    text="Bass Sound",
                    font_size=Typography.SECTION,
                    color="#58C4DD",
                    ref_name="bass_title",
                ),
                duration=1.2,
            ),
            Write(
                target=Subtitle(
                    text="Low, focused, warm",
                    color="#AAAAAA",
                    ref_name="bass_subtitle",
                ),
                duration=0.8,
            ),
            Write(
                target=FrequencySpectrum(
                    frequencies=[(60, 0.9), (120, 0.8), (250, 0.5), (800, 0.2)],
                    width=8.0,
                    height=3.2,
                    ref_name="bass_spectrum",
                    layout_role="main",
                ),
                duration=1.8,
            ),
            Write(
                target=CodeBlock(
                    code='note("<0 0 5 0>")\n  .s("square")\n  .add(-12)\n  .cutoff(700)',
                    font_size=18,
                    position="DOWN",
                    ref_name="bass_code",
                ),
                duration=1.6,
            ),
        ],
    ),
]


class Lesson04BassSoundScene(DeclarativeScene):
    """Runtime wrapper for lesson04_bass_sound spec."""

    video = video
