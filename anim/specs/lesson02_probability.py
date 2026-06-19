"""
Lesson 02 Step 10: Probability and Variation
Shows how randomness creates organic, evolving patterns
"""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from anim.animation_constants import Typography
from anim.video_dsl import Video, Scene, Audio
from anim.video_dsl.actions import Write, FadeIn
from anim.video_dsl.components import CodeBlock, ProbabilityGrid, SignalTimeline
from anim.video_dsl.runtime import DeclarativeScene

video = Video(
    title="Lesson 02 Step 10 · Probability",
    duration=50,
    pattern='note("0 2? 4 5?").scale("C:major").sometimes(x => x.fast(2))',
    audio=Audio(pattern_file="", voiceover_service="gtts"),
)

video.scenes = [
    Scene(
        name="intro",
        duration=8,
        voiceover="Real music has variation. Let's add controlled randomness with probability.",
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
                target=SignalTimeline(
                    values=[0, 2, 4, 5],
                    repeating=True,
                    predictable=True,
                    cycles=4
                ),
                duration=2.0
            )
        ]
    ),
    
    Scene(
        name="question_mark",
        duration=15,
        voiceover="The question mark means maybe. Note 2 question mark plays 50 percent of the time, creating gaps.",
        audio=[
            video.audio.play(
                pattern='note("0 2? 4 5?").scale("C:major").s("piano")',
                pattern_mode="js",
                start_after=3.0,
                fade_out=0.3,
                duration=10.0,
                pattern_cycles=4,
            ),
        ],
        visuals=[
            FadeIn(
                target=CodeBlock(code='note("0 2? 4 5?")'),
                duration=2.0
            ),
            FadeIn(

                target=ProbabilityGrid(
                    values=[
                        {"note": 0, "probability": 1.0, "plays": True},
                        {"note": 2, "probability": 0.5, "plays": [True, False, True, False]},
                        {"note": 4, "probability": 1.0, "plays": True},
                        {"note": 5, "probability": 0.5, "plays": [False, True, False, True]}
                    ],
                    cycles=4,
                    show_probability_bars=True
                ),

                duration=4.0

            )
        ]
    ),
    
    Scene(
        name="custom_probability",
        duration=12,
        voiceover="You can set exact probabilities. Colon 0.2 means 20 percent chance, creating rare surprises.",
        audio=[
            video.audio.play(
                pattern='note("0 2:0.2 4 5:0.8").scale("C:major").s("piano")',
                pattern_mode="js",
                start_after=2.5,
                fade_out=0.3,
                duration=8.0,
                pattern_cycles=4,
            ),
        ],
        visuals=[
            Write(
                target=CodeBlock(code='note("0 2:0.2 4 5:0.8")'),
                duration=2.0
            ),
            FadeIn(
                target=ProbabilityGrid(
                    values=[
                        {"note": 0, "probability": 1.0},
                        {"note": 2, "probability": 0.2},
                        {"note": 4, "probability": 1.0},
                        {"note": 5, "probability": 0.8}
                    ],
                    show_different_heights=True,
                    cycles=8
                ),
                duration=3.0
            )
        ]
    ),
    
    Scene(
        name="sometimes_function",
        duration=15,
        voiceover="The sometimes function applies effects randomly. Sometimes fast 2 occasionally doubles the speed.",
        audio=[
            video.audio.play(
                pattern='note("0 2 4 5").scale("C:major").s("piano").sometimes(x => x.fast(2))',
                pattern_mode="js",
                start_after=3.0,
                fade_out=0.3,
                duration=10.0,
                pattern_cycles=4,
            ),
        ],
        visuals=[
            Write(
                target=CodeBlock(code='.sometimes(x => x.fast(2))'),
                duration=2.0
            ),
            FadeIn(
                target=SignalTimeline(
                    base_pattern=[0, 2, 4, 5],
                    sometimes_effect="fast(2)",
                    effect_probability=0.5,
                    cycles=8,
                    show_effect_highlights=True
                ),
                duration=4.0
            )
        ]
    )
]


class Lesson02ProbabilityScene(DeclarativeScene):
    video = video
