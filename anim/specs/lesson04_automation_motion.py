"""Declarative runtime spec for Lesson 04 Step 04: Automation Motion."""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from anim.animation_constants import Typography
from anim.video_dsl import Audio, DeclarativeScene, Scene, Video, Write
from anim.video_dsl.components import CodeBlock, Subtitle, Title, WaveformAutomation

video = Video(
    title="Lesson 04 · Sound Design · Step 04: Automation",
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
        name="automation",
        duration=18,
        voiceover="Automation moves sound over time. Cutoff and panning can breathe together.",
        audio=[
            video.audio.play(
                pattern='note("0 2 4 5 7 9 7 5").scale("C:major").s("triangle").cutoff(sine.range(600, 2400).slow(3)).pan(sine.range(0.2, 0.8).slow(5)).gain(0.55)',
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
                    text="Automation Motion",
                    font_size=Typography.SECTION,
                    color="#FF6B6B",
                    ref_name="auto_title",
                ),
                duration=1.2,
            ),
            Write(
                target=Subtitle(
                    text="Cutoff + pan movement",
                    color="#AAAAAA",
                    ref_name="auto_subtitle",
                ),
                duration=0.8,
            ),
            Write(
                target=WaveformAutomation(
                    signal_type="sine",
                    range_min=600,
                    range_max=2400,
                    duration=3.0,
                    width=7.8,
                    height=1.4,
                    label="cutoff (Hz)",
                    color="#FF6B6B",
                    show_range_lines=True,
                    ref_name="auto_cutoff",
                    layout_role="main",
                ),
                duration=1.8,
            ),
            Write(
                target=WaveformAutomation(
                    signal_type="sine",
                    range_min=0.2,
                    range_max=0.8,
                    duration=5.0,
                    width=7.8,
                    height=1.4,
                    label="pan",
                    color="#4CAF50",
                    show_range_lines=True,
                    ref_name="auto_pan",
                    layout_role="main",
                ),
                duration=1.8,
            ),
            Write(
                target=CodeBlock(
                    code='cutoff(sine.range(600, 2400).slow(3))\n.pan(sine.range(0.2, 0.8).slow(5))',
                    font_size=18,
                    position="DOWN",
                    ref_name="auto_code",
                ),
                duration=1.6,
            ),
        ],
    ),
]


class Lesson04AutomationMotionScene(DeclarativeScene):
    """Runtime wrapper for lesson04_automation_motion spec."""

    video = video
