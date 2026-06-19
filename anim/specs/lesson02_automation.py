"""Declarative runtime spec for Lesson 02's Automation visualization.

Shows how parameters can be automated over time using signals.
"""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from anim.animation_constants import Typography
from anim.video_dsl import (
    Animate,
    Audio,
    Create,
    DeclarativeScene,
    FadeIn,
    FadeOut,
    Scene,
    Video,
    Write,
)
from anim.video_dsl.components import (
    Title,
    Subtitle,
    WaveformAutomation,
    CodeBlock,
    PianoRoll,
)

video = Video(
    title="Lesson 02 · Parameter Automation",
    duration=50,
    pattern="",
    audio=Audio(
        pattern_file="",
        voiceover_service="gtts",
        gain=-6.0,
    ),
)

video.scenes = [
    Scene(
        name="intro",
        duration=6,
        voiceover="So far, everything stays the same. "
                  "Real music evolves over time with automation.",
        visuals=[
            Write(
                target=Title(
                    text="Automation: Movement Over Time",
                    font_size=Typography.SECTION,
                    color="#FF6B6B",
                    ref_name="auto_title",
                ),
                duration=1.5,
            ),
            Write(
                target=Subtitle(
                    text="Bringing parameters to life",
                    color="#BBBBBB",
                    ref_name="auto_subtitle",
                ),
                duration=1.0,
            ),
        ],
    ),
    Scene(
        name="static_parameter",
        duration=10,
        voiceover="A fixed cutoff sounds static. "
                  "Here's a horizontal line at two thousand Hertz labeled cutoff.",
        audio=[
            video.audio.play(
                pattern='note("0 2 4 5 7").s("sawtooth").cutoff(2000)',
                pattern_mode="js",
                start_after=2.0,
                fade_out=0.3,
                duration=6.0,
                pattern_cycles=2,
            ),
        ],
        visuals=[
            FadeOut(target="auto_title", duration=0.5),
            FadeOut(target="auto_subtitle", duration=0.5),
            # Show code with static parameter
            Write(
                target=CodeBlock(
                    code='note("0 2 4 5 7").cutoff(2000)',
                    font_size=26,
                    ref_name="static_code",
                ),
                duration=1.5,
            ),
            # Show piano roll
            FadeIn(
                target=PianoRoll(
                    notes=[
                        (0, 0.0, 0.8),
                        (2, 1.0, 0.8),
                        (4, 2.0, 0.8),
                        (5, 3.0, 0.8),
                        (7, 4.0, 0.8),
                    ],
                    width=8.0,
                    height=3.0,
                    time_range=(0, 5),
                    pitch_range=(-2, 10),
                    show_piano_keys=False,
                    ref_name="melody_static",
                ),
                duration=1.5,
            ),
            # Show flat automation line
            Create(
                target=WaveformAutomation(
                    signal_type="sine",  # Will be flat initially
                    range_min=2000,
                    range_max=2000,  # Same as min = flat line
                    duration=4.0,
                    width=8.0,
                    height=1.5,
                    label="cutoff (Hz)",
                    color="#888888",
                    ref_name="flat_auto",
                ),
                duration=2.0,
            ),
        ],
    ),
    Scene(
        name="sine_automation",
        duration=14,
        voiceover="Sine creates a smooth up-and-down movement. "
                  "The horizontal line morphs into a sine wave. "
                  "As the playhead moves, the cutoff follows the wave.",
        audio=[
            video.audio.play(
                pattern='note("0 2 4 5 7").s("sawtooth").cutoff(sine.range(500, 3000).slow(4))',
                pattern_mode="js",
                start_after=2.5,
                fade_out=0.3,
                duration=10.0,
                pattern_cycles=3,
            ),
        ],
        visuals=[
            # Update code
            FadeOut(target="static_code", duration=0.5),
            Write(
                target=CodeBlock(
                    code='note("0 2 4 5 7").cutoff(sine.range(500, 3000).slow(4))',
                    font_size=22,
                    ref_name="sine_code",
                ),
                duration=1.5,
            ),
            # Replace flat line with sine wave
            FadeOut(target="flat_auto", duration=0.5),
            Create(
                target=WaveformAutomation(
                    signal_type="sine",
                    range_min=500,
                    range_max=3000,
                    duration=4.0,
                    width=8.0,
                    height=1.5,
                    label="cutoff (Hz)",
                    color="#FF6B6B",
                    show_range_lines=True,
                    ref_name="sine_auto",
                ),
                duration=2.5,
            ),
        ],
    ),
    Scene(
        name="range_control",
        duration=12,
        voiceover="Range controls how far the automation moves. "
                  "A wide range sweeps from five hundred to three thousand. "
                  "A narrow range only moves from one thousand to fifteen hundred.",
        visuals=[
            FadeOut(target="sine_code", duration=0.5),
            FadeOut(target="sine_auto", duration=0.5),
            # Split screen: wide vs narrow range
            Write(
                target=Title(
                    text="Wide Range vs Narrow Range",
                    font_size=Typography.EXPLANATION,
                    color="#FFFF00",
                    ref_name="range_title",
                ),
                duration=1.0,
            ),
            Create(
                target=WaveformAutomation(
                    signal_type="sine",
                    range_min=500,
                    range_max=3000,
                    duration=4.0,
                    width=5.0,
                    height=2.0,
                    label="wide",
                    color="#FF6B6B",
                    ref_name="wide_auto",
                ),
                duration=2.0,
            ),
            Create(
                target=WaveformAutomation(
                    signal_type="sine",
                    range_min=1000,
                    range_max=1500,
                    duration=4.0,
                    width=5.0,
                    height=2.0,
                    label="narrow",
                    color="#4CAF50",
                    ref_name="narrow_auto",
                ),
                duration=2.0,
            ),
        ],
    ),
    Scene(
        name="speed_control",
        duration=8,
        voiceover="Slow controls the speed of automation. "
                  "Slow four means four cycles per wave. "
                  "Slow one means one cycle per wave - much faster.",
        visuals=[
            FadeOut(target="range_title", duration=0.5),
            FadeOut(target="wide_auto", duration=0.5),
            FadeOut(target="narrow_auto", duration=0.5),
            # Show different speeds
            Create(
                target=WaveformAutomation(
                    signal_type="sine",
                    range_min=500,
                    range_max=3000,
                    duration=4.0,
                    width=8.0,
                    height=1.8,
                    label=".slow(4) - gentle",
                    color="#FF6B6B",
                    ref_name="slow_auto",
                ),
                duration=2.0,
            ),
            Create(
                target=WaveformAutomation(
                    signal_type="sine",
                    range_min=500,
                    range_max=3000,
                    duration=1.0,
                    width=8.0,
                    height=1.8,
                    label=".slow(1) - rapid",
                    color="#4CAF50",
                    ref_name="fast_auto",
                ),
                duration=2.0,
            ),
        ],
    ),
]


class Lesson02AutomationScene(DeclarativeScene):
    """Runtime wrapper for lesson02_automation spec."""

    video = video
