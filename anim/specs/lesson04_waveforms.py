"""Declarative runtime spec for Lesson 04 Step 01: Waveform Palette."""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from anim.animation_constants import Typography
from anim.video_dsl import Audio, DeclarativeScene, Scene, Video, Write
from anim.video_dsl.components import CodeBlock, SignalTimeline, Subtitle, Title

video = Video(
    title="Lesson 04 · Sound Design · Step 01: Waveforms",
    duration=16,
    pattern="",
    audio=Audio(
        pattern_file="",
        voiceover_service="gtts",
        gain=-6.0,
    ),
)

video.scenes = [
    Scene(
        name="waveforms",
        duration=16,
        voiceover="Waveforms are the raw material of synth sound. Each cycle can use a different shape.",
        audio=[
            video.audio.play(
                pattern='note("0 2 4 5 7").scale("C:major").s("<sine triangle sawtooth square>").gain(0.6)',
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
                    text="Waveform Palette",
                    font_size=Typography.SECTION,
                    color="#58C4DD",
                    ref_name="wave_title",
                ),
                duration=1.2,
            ),
            Write(
                target=Subtitle(
                    text="Sine, triangle, saw, square",
                    color="#AAAAAA",
                    ref_name="wave_subtitle",
                ),
                duration=0.8,
            ),
            Write(
                target=SignalTimeline(
                    cycles=4,
                    patterns=["sine", "triangle", "saw", "square"],
                    width=8.5,
                    height=1.8,
                    ref_name="wave_timeline",
                    layout_role="main",
                ),
                duration=1.6,
            ),
            Write(
                target=CodeBlock(
                    code='note("0 2 4 5 7")\n  .s("<sine triangle sawtooth square>")',
                    font_size=20,
                    position="DOWN",
                    ref_name="wave_code",
                ),
                duration=1.6,
            ),
        ],
    ),
]


class Lesson04WaveformsScene(DeclarativeScene):
    """Runtime wrapper for lesson04_waveforms spec."""

    video = video
