"""
Lesson 02 Step 7: Layering Melodies
Shows how multiple melodic lines create rich textures
"""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from anim.animation_constants import Typography
from anim.video_dsl import Video, Scene, Audio
from anim.video_dsl.actions import Write, FadeIn
from anim.video_dsl.components import CodeBlock, PianoRoll, LayerStack
from anim.video_dsl.runtime import DeclarativeScene

video = Video(
    title="Lesson 02 Step 7 · Layering Melodies",
    duration=50,
    pattern='stack(note("0 2 4 5").slow(2), note("7 5 4 2"), note("0").octave(2))',
    audio=Audio(pattern_file="", voiceover_service="gtts"),
)

video.scenes = [
    Scene(
        name="intro",
        duration=8,
        voiceover="Multiple melodies playing together create harmony and texture. Let's build layers.",
        audio=[
            video.audio.play(
                pattern='note("0 2 4 5").scale("C:major").s("piano")',
                pattern_mode="js",
                start_after=2.0,
                fade_out=0.3,
                duration=5.0,
                pattern_cycles=2,
            ),
        ],
        visuals=[
            Write(
                target=CodeBlock(code='note("0 2 4 5")'),
                duration=2.0
            ),
            FadeIn(
                target=PianoRoll(
                    notes=[0, 2, 4, 5],
                    scale="C:major",
                    color="#5cb3ff",
                    label="Main Melody"
                ),
                duration=2.0
            )
        ]
    ),
    
    Scene(
        name="slow_top_layer",
        duration=12,
        voiceover="The slow function makes notes last longer. Slow 2 means each note takes two cycles.",
        audio=[
            video.audio.play(
                pattern='note("0 2 4 5").scale("C:major").slow(2).s("piano")',
                pattern_mode="js",
                start_after=3.0,
                fade_out=0.3,
                duration=8.0,
                pattern_cycles=2,
            ),
        ],
        visuals=[
            FadeIn(
                target=CodeBlock(code='note("0 2 4 5").slow(2)'),
                duration=2.0
            ),
            FadeIn(

                target=PianoRoll(
                    notes=[0, 2, 4, 5],
                    durations=[2, 2, 2, 2],
                    scale="C:major",
                    color="#5cb3ff",
                    show_duration_lines=True
                ),

                duration=3.0

            )
        ]
    ),
    
    Scene(
        name="add_counter_melody",
        duration=15,
        voiceover="A counter-melody moves in the opposite direction. While the first melody rises slowly, this one dances quickly.",
        audio=[
            video.audio.play(
                pattern='stack(note("0 2 4 5").scale("C:major").slow(2).s("piano"), note("7 5 4 2").scale("C:major").s("piano"))',
                pattern_mode="js",
                start_after=3.0,
                fade_out=0.3,
                duration=10.0,
                pattern_cycles=2,
            ),
        ],
        visuals=[
            Write(
                target=CodeBlock(code='note("7 5 4 2")'),
                duration=2.0
            ),
            FadeIn(
                target=PianoRoll(
                    notes=[7, 5, 4, 2],
                    scale="C:major",
                    color="#FF6B6B",
                    label="Counter-melody",
                    position_middle=True
                ),
                duration=2.0
            ),
            FadeIn(
                target=LayerStack(
                    layers=[
                        {"notes": [0, 2, 4, 5], "durations": [2, 2, 2, 2], "color": "#5cb3ff"},
                        {"notes": [7, 5, 4, 2], "durations": [1, 1, 1, 1], "color": "#FF6B6B"}
                    ],
                    show_interaction=True
                ),
                duration=3.0
            )
        ]
    ),
    
    Scene(
        name="add_bass",
        duration=15,
        voiceover="Adding bass completes the texture. Now we have slow harmony, fast melody, and deep foundation.",
        audio=[
            video.audio.play(
                pattern='stack(note("0 2 4 5").scale("C:major").slow(2).s("piano"), note("7 5 4 2").scale("C:major").s("piano"), note("0").scale("C:major").octave(2).s("piano"))',
                pattern_mode="js",
                start_after=4.0,
                fade_out=0.4,
                duration=10.0,
                pattern_cycles=2,
            ),
        ],
        visuals=[
            Write(
                target=CodeBlock(code='stack(\n  note("0 2 4 5").slow(2),\n  note("7 5 4 2"),\n  note("0").octave(2)\n)'),
                duration=3.0
            ),
            FadeIn(
                target=LayerStack(
                    layers=[
                        {"notes": [0, 2, 4, 5], "durations": [2, 2, 2, 2], "color": "#5cb3ff", "label": "Harmony"},
                        {"notes": [7, 5, 4, 2], "durations": [1, 1, 1, 1], "color": "#FF6B6B", "label": "Melody"},
                        {"notes": [0], "octave": 2, "color": "#9C27B0", "label": "Bass"}
                    ],
                    show_complete_texture=True
                ),
                duration=4.0
            )
        ]
    )
]


class Lesson02LayeringScene(DeclarativeScene):
    video = video
