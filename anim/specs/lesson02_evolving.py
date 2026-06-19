"""
Lesson 02 Step 8: Evolving Melodies with Signals
Shows how signal alternation creates variety over time
"""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from anim.animation_constants import Typography
from anim.video_dsl import Video, Scene, Audio
from anim.video_dsl.actions import Write, FadeIn
from anim.video_dsl.components import CodeBlock, PianoRoll, SignalTimeline
from anim.video_dsl.runtime import DeclarativeScene

video = Video(
    title="Lesson 02 Step 8 · Evolving Melodies",
    duration=45,
    pattern='note("<0 2 4 5>").scale("C:major").s("sawtooth")',
    audio=Audio(pattern_file="", voiceover_service="gtts"),
)

video.scenes = [
    Scene(
        name="intro",
        duration=8,
        voiceover="Patterns don't have to repeat exactly. The angle brackets create alternation.",
        audio=[
            video.audio.play(
                pattern='note("0 2 4 5").scale("C:major").s("sawtooth")',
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
                    repeating=True,
                    cycles=4
                ),
                duration=2.0
            )
        ]
    ),
    
    Scene(
        name="angle_brackets",
        duration=12,
        voiceover="Angle brackets switch between values each cycle. Cycle 1 plays 0, cycle 2 plays 2, cycle 3 plays 4, then 5.",
        audio=[
            video.audio.play(
                pattern='note("<0 2 4 5>").scale("C:major").s("sawtooth")',
                pattern_mode="js",
                start_after=3.0,
                fade_out=0.3,
                duration=8.0,
                pattern_cycles=4,
            ),
        ],
        visuals=[
            FadeIn(
                target=CodeBlock(code='note("<0 2 4 5>")'),
                duration=2.0
            ),
            FadeIn(

                target=SignalTimeline(
                    values=[0, 2, 4, 5],
                    alternation=True,
                    cycles=4,
                    show_cycle_labels=True
                ),

                duration=3.0

            )
        ]
    ),
    
    Scene(
        name="phrase_evolution",
        duration=15,
        voiceover="This creates evolving phrases. Each cycle brings a different flavor while staying in key.",
        audio=[
            video.audio.play(
                pattern='note("<[0 2 4] [2 4 5] [4 5 7] [5 7 9]>").scale("C:major").s("sawtooth")',
                pattern_mode="js",
                start_after=4.0,
                fade_out=0.4,
                duration=10.0,
                pattern_cycles=4,
            ),
        ],
        visuals=[
            Write(
                target=CodeBlock(code='note("<[0 2 4] [2 4 5] [4 5 7] [5 7 9]>")'),
                duration=3.0
            ),
            FadeIn(
                target=SignalTimeline(
                    values=[[0, 2, 4], [2, 4, 5], [4, 5, 7], [5, 7, 9]],
                    alternation=True,
                    cycles=4,
                    show_phrase_labels=True,
                    show_evolution_arrows=True
                ),
                duration=4.0
            )
        ]
    ),
    
    Scene(
        name="nested_alternation",
        duration=10,
        voiceover="You can nest alternations. The melody now has multiple levels of variation.",
        audio=[
            video.audio.play(
                pattern='note("<<0 2> <4 5>>").scale("C:major").s("sawtooth")',
                pattern_mode="js",
                start_after=2.5,
                fade_out=0.3,
                duration=6.0,
                pattern_cycles=4,
            ),
        ],
        visuals=[
            Write(
                target=CodeBlock(code='note("<<0 2> <4 5>>")'),
                duration=2.0
            ),
            FadeIn(
                target=SignalTimeline(
                    nested_alternation=True,
                    show_tree_structure=True
                ),
                duration=3.0
            )
        ]
    )
]


class Lesson02EvolvingMelodiesScene(DeclarativeScene):
    video = video
