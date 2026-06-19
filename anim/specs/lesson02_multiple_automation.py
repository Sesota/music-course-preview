"""
Lesson 02 Step 6: Multiple Parameter Automation
Shows how multiple automations work together
"""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from anim.animation_constants import Typography
from anim.video_dsl import Video, Scene, Audio
from anim.video_dsl.actions import Write, FadeIn
from anim.video_dsl.components import CodeBlock, WaveformAutomation, ParameterGraph, Title, Subtitle
from anim.video_dsl.runtime import DeclarativeScene

video = Video(
    title="Lesson 02 Step 6 · Multiple Automations",
    duration=45,
    pattern='note("0 2 4 5").s("sawtooth").cutoff(sine.range(500, 3000).slow(4)).resonance(sine.range(5, 20).slow(2))',
    audio=Audio(pattern_file="", voiceover_service="gtts"),
)

video.scenes = [
    Scene(
        name="intro",
        duration=8,
        voiceover="You can automate multiple parameters at once. Let's control cutoff and resonance together.",
        audio=[
            video.audio.play(
                pattern='note("0 2 4 5").s("sawtooth").cutoff(sine.range(500, 3000).slow(4))',
                pattern_mode="js",
                start_after=2.0,
                fade_out=0.3,
                duration=5.0,
                pattern_cycles=2,
            ),
        ],
        visuals=[
            Write(
                target=CodeBlock(code='.cutoff(sine.range(500, 3000).slow(4))'),
                duration=2.0
            ),
            FadeIn(
                target=WaveformAutomation(
                    signal_type="sine",
                    min_value=500,
                    max_value=3000,
                    speed=4,
                    color="#4CAF50",
                    label="Cutoff"
                ),
                duration=2.0
            )
        ]
    ),
    
    Scene(
        name="add_resonance",
        duration=12,
        voiceover="Resonance emphasizes frequencies near the cutoff. A sine wave at a different speed creates complex movement.",
        audio=[
            video.audio.play(
                pattern='note("0 2 4 5").s("sawtooth").cutoff(sine.range(500, 3000).slow(4)).resonance(sine.range(5, 20).slow(2))',
                pattern_mode="js",
                start_after=3.0,
                fade_out=0.3,
                duration=8.0,
                pattern_cycles=2,
            ),
        ],
        visuals=[
            Write(
                target=CodeBlock(code='.resonance(sine.range(5, 20).slow(2))'),
                duration=2.0
            ),
            FadeIn(
                target=WaveformAutomation(
                    signal_type="sine",
                    min_value=5,
                    max_value=20,
                    speed=2,
                    color="#FF6B6B",
                    label="Resonance",
                    position_below=True
                ),
                duration=2.0
            )
        ]
    ),
    
    Scene(
        name="interaction",
        duration=15,
        voiceover="The two automations interact. When cutoff is high and resonance peaks, you get a bright, piercing tone.",
        audio=[
            video.audio.play(
                pattern='note("0 2 4 5").s("sawtooth").cutoff(sine.range(500, 3000).slow(4)).resonance(sine.range(5, 20).slow(2))',
                pattern_mode="js",
                start_after=2.0,
                fade_out=0.4,
                duration=12.0,
                pattern_cycles=3,
            ),
        ],
        visuals=[
            FadeIn(
                target=ParameterGraph(
                    show_both=True,
                    cutoff_wave=True,
                    resonance_wave=True,
                    highlight_interaction_points=True
                ),
                duration=5.0
            ),
            FadeIn(
                target=WaveformAutomation(
                    signal_type="combined",
                    show_result=True,
                    label="Combined Effect"
                ),
                duration=3.0
            )
        ]
    ),
    
    Scene(
        name="different_speeds",
        duration=10,
        voiceover="Using different speeds creates evolving textures. The patterns drift in and out of phase.",
        audio=[
            video.audio.play(
                pattern='note("0 2 4 5").s("sawtooth").cutoff(sine.range(500, 3000).slow(4)).resonance(sine.range(5, 20).slow(2))',
                pattern_mode="js",
                start_after=2.0,
                fade_out=0.3,
                duration=7.0,
                pattern_cycles=4,
            ),
        ],
        visuals=[
            FadeIn(
                target=ParameterGraph(
                    show_phase_drift=True,
                    cycles=8
                ),
                duration=4.0
            )
        ]
    )
]


class Lesson02MultipleAutomationScene(DeclarativeScene):
    video = video
