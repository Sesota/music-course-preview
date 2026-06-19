"""
Lesson 02 Step 9: Complete Melodic Piece
Shows how all elements combine into a full composition
"""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from anim.animation_constants import Typography
from anim.video_dsl import Video, Scene, Audio
from anim.video_dsl.actions import Write, FadeIn
from anim.video_dsl.components import CodeBlock, LayerStack, CompositionView
from anim.video_dsl.runtime import DeclarativeScene

video = Video(
    title="Lesson 02 Step 9 · Complete Piece",
    duration=55,
    pattern='stack(note("0 2 4 5").slow(2).cutoff(sine.range(500,2000).slow(4)), note("7 5 4 2"), note("0").octave(2))',
    audio=Audio(pattern_file="", voiceover_service="gtts"),
)

video.scenes = [
    Scene(
        name="intro",
        duration=8,
        voiceover="Let's combine everything: layered melodies, bass, rhythm, and automation.",
        visuals=[
            FadeIn(
                target=CompositionView(
                    show_title="Complete Melodic Piece",
                    components=["Melody", "Harmony", "Bass", "Automation"]
                ),
                duration=3.0
            )
        ]
    ),
    
    Scene(
        name="build_layer_1",
        duration=12,
        voiceover="Start with a slow harmonic layer. Long notes with a sweeping filter create atmosphere.",
        audio=[
            video.audio.play(
                pattern='note("0 2 4 5").scale("C:major").slow(2).s("sawtooth").cutoff(sine.range(500, 2000).slow(4))',
                pattern_mode="js",
                start_after=4.0,
                fade_out=0.3,
                duration=7.0,
                pattern_cycles=2,
            ),
        ],
        visuals=[
            Write(
                target=CodeBlock(code='note("0 2 4 5").slow(2)\n  .cutoff(sine.range(500, 2000).slow(4))'),
                duration=3.0
            ),
            FadeIn(
                target=LayerStack(
                    layers=[
                        {
                            "notes": [0, 2, 4, 5],
                            "durations": [2, 2, 2, 2],
                            "color": "#5cb3ff",
                            "label": "Harmony",
                            "automation": "cutoff"
                        }
                    ],
                    show_waveform=True
                ),
                duration=3.0
            )
        ]
    ),
    
    Scene(
        name="add_melody",
        duration=12,
        voiceover="Add a faster melodic line on top. It dances over the slow harmony.",
        audio=[
            video.audio.play(
                pattern='stack(note("0 2 4 5").scale("C:major").slow(2).s("sawtooth").cutoff(sine.range(500, 2000).slow(4)), note("7 5 4 2").scale("C:major").s("triangle"))',
                pattern_mode="js",
                start_after=3.0,
                fade_out=0.3,
                duration=8.0,
                pattern_cycles=2,
            ),
        ],
        visuals=[
            Write(
                target=CodeBlock(code='note("7 5 4 2").s("triangle")'),
                duration=2.0
            ),
            FadeIn(

                target=LayerStack(
                    layers=[
                        {"notes": [0, 2, 4, 5], "durations": [2, 2, 2, 2], "color": "#5cb3ff", "label": "Harmony"},
                        {"notes": [7, 5, 4, 2], "durations": [1, 1, 1, 1], "color": "#FF6B6B", "label": "Melody"}
                    ],
                    show_interaction=True
                ),

                duration=3.0

            )
        ]
    ),
    
    Scene(
        name="add_bass",
        duration=13,
        voiceover="A deep bass note anchors everything. The complete texture now has depth and movement.",
        audio=[
            video.audio.play(
                pattern='stack(note("0 2 4 5").scale("C:major").slow(2).s("sawtooth").cutoff(sine.range(500, 2000).slow(4)), note("7 5 4 2").scale("C:major").s("triangle"), note("0").scale("C:major").octave(2).s("sawtooth"))',
                pattern_mode="js",
                start_after=3.0,
                fade_out=0.4,
                duration=9.0,
                pattern_cycles=2,
            ),
        ],
        visuals=[
            Write(
                target=CodeBlock(code='note("0").octave(2).s("sawtooth")'),
                duration=2.0
            ),
            FadeIn(

                target=LayerStack(
                    layers=[
                        {"notes": [0, 2, 4, 5], "color": "#5cb3ff", "label": "Harmony"},
                        {"notes": [7, 5, 4, 2], "color": "#FF6B6B", "label": "Melody"},
                        {"notes": [0], "octave": 2, "color": "#9C27B0", "label": "Bass"}
                    ],
                    show_complete_view=True
                ),

                duration=4.0

            )
        ]
    ),
    
    Scene(
        name="complete_code",
        duration=10,
        voiceover="Here's the complete code. Each element serves a purpose in the musical texture.",
        audio=[
            video.audio.play(
                pattern='stack(note("0 2 4 5").scale("C:major").slow(2).s("sawtooth").cutoff(sine.range(500, 2000).slow(4)), note("7 5 4 2").scale("C:major").s("triangle"), note("0").scale("C:major").octave(2).s("sawtooth"))',
                pattern_mode="js",
                start_after=2.0,
                fade_out=0.4,
                duration=7.0,
                pattern_cycles=2,
            ),
        ],
        visuals=[
            FadeIn(
                target=CodeBlock(
                    code='stack(\n  note("0 2 4 5").slow(2)\n    .cutoff(sine.range(500, 2000).slow(4)),\n  note("7 5 4 2").s("triangle"),\n  note("0").octave(2).s("sawtooth")\n)',
                    show_complete=True
                ),
                duration=3.0
            ),
            FadeIn(
                target=CompositionView(
                    show_all_layers=True,
                    highlight_interactions=True
                ),
                duration=3.0
            )
        ]
    )
]


class Lesson02CompletePieceScene(DeclarativeScene):
    video = video
