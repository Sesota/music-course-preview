"""
Lesson 02 Step 3: Melodic Rhythm
Shows how mini-notation rhythm patterns combine with pitch
"""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from anim.animation_constants import Typography
from anim.video_dsl import Video, Scene, Audio
from anim.video_dsl.actions import Write, FadeIn, FadeOut
from anim.video_dsl.components import CodeBlock, PianoRoll, BeatGrid
from anim.video_dsl.runtime import DeclarativeScene

video = Video(
    title="Lesson 02 Step 3 · Melodic Rhythm",
    duration=40,
    pattern='note("0*2 2 4 [5 7] 5 4 2*2 0").scale("C:major").s("sawtooth")',
    audio=Audio(pattern_file="", voiceover_service="gtts"),
)

video.scenes = [
    Scene(
        name="intro",
        duration=8,
        voiceover="So far, every note plays evenly. Let's add rhythmic interest using mini-notation.",
        audio=[
            video.audio.play(
                pattern='note("0 2 4 5 7").scale("C:major").s("sawtooth")',
                pattern_mode="js",
                start_after=2.0,
                fade_out=0.3,
                duration=5.0,
                pattern_cycles=2,
            ),
        ],
        visuals=[
            Write(
                target=CodeBlock(code='note("0 2 4 5 7")'),
                duration=2.0
            ),
            FadeIn(
                target=PianoRoll(
                    notes=[0, 2, 4, 5, 7],
                    durations=[1.0, 1.0, 1.0, 1.0, 1.0],
                    scale="C:major",
                    highlight_color="#5cb3ff"
                ),
                duration=2.0
            ),
            FadeIn(
                target=BeatGrid(num_beats=5, equal_spacing=True),
                duration=2.0
            )
        ]
    ),
    
    Scene(
        name="multiply",
        duration=12,
        voiceover="The star multiplies a note. The pattern 0 star 2 plays note 0 twice as fast.",
        audio=[
            video.audio.play(
                pattern='note("0*2 2 4 5 7").scale("C:major").s("sawtooth")',
                pattern_mode="js",
                start_after=2.5,
                fade_out=0.3,
                duration=8.0,
                pattern_cycles=2,
            ),
        ],
        visuals=[
            FadeIn(
                target=CodeBlock(code='note("0*2 2 4 5 7")'),
                duration=2.0
            ),
            FadeIn(

                target=PianoRoll(
                    notes=[0, 0, 2, 4, 5, 7],
                    durations=[0.5, 0.5, 1.0, 1.0, 1.0, 1.0],
                    scale="C:major",
                    highlight_notes=[0]
                ),

                duration=3.0

            )
        ]
    ),
    
    Scene(
        name="brackets",
        duration=10,
        voiceover="Brackets group notes to fit in one slot. Brackets 5 7 plays two notes in the time of one.",
        audio=[
            video.audio.play(
                pattern='note("0*2 2 4 [5 7]").scale("C:major").s("sawtooth")',
                pattern_mode="js",
                start_after=2.5,
                fade_out=0.3,
                duration=6.0,
                pattern_cycles=2,
            ),
        ],
        visuals=[
            FadeIn(
                target=CodeBlock(code='note("0*2 2 4 [5 7]")'),
                duration=2.0
            ),
            FadeIn(

                target=PianoRoll(
                    notes=[0, 0, 2, 4, 5, 7],
                    durations=[0.5, 0.5, 1.0, 1.0, 0.5, 0.5],
                    scale="C:major",
                    highlight_notes=[5, 7],
                    bracket_groups=[(4, 5)]
                ),

                duration=3.0

            )
        ]
    ),
    
    Scene(
        name="complete_pattern",
        duration=10,
        voiceover="Combining these techniques creates rhythmic melodies. The pattern now has fast runs and flowing phrases.",
        audio=[
            video.audio.play(
                pattern='note("0*2 2 4 [5 7] 5 4 2*2 0").scale("C:major").s("sawtooth")',
                pattern_mode="js",
                start_after=2.5,
                fade_out=0.3,
                duration=6.0,
                pattern_cycles=2,
            ),
        ],
        visuals=[
            Write(
                target=CodeBlock(code='note("0*2 2 4 [5 7] 5 4 2*2 0")'),
                duration=2.0
            ),
            FadeIn(
                target=PianoRoll(
                    notes=[0, 0, 2, 4, 5, 7, 5, 4, 2, 2, 0],
                    durations=[0.5, 0.5, 1.0, 1.0, 0.5, 0.5, 1.0, 1.0, 0.5, 0.5, 1.0],
                    scale="C:major",
                    show_phrase_arc=True
                ),
                duration=3.0
            )
        ]
    )
]


class Lesson02MelodicRhythmScene(DeclarativeScene):
    video = video
