"""
Lesson 02 Step 4: Bass Support
Shows how bass notes provide harmonic foundation
"""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from anim.animation_constants import Typography
from anim.video_dsl import Video, Scene, Audio
from anim.video_dsl.actions import Write, FadeIn
from anim.video_dsl.components import CodeBlock, PianoRoll, FrequencySpectrum
from anim.video_dsl.runtime import DeclarativeScene

video = Video(
    title="Lesson 02 Step 4 · Bass Support",
    duration=35,
    pattern='stack(note("0 2 4 5").scale("C:major").s("sawtooth"), note("0").scale("C:major").octave(2).s("sawtooth"))',
    audio=Audio(pattern_file="", voiceover_service="gtts"),
)

video.scenes = [
    Scene(
        name="intro",
        duration=8,
        voiceover="Melodies sound better with bass support. Let's add a low foundation.",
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
                target=CodeBlock(code='note("0 2 4 5").s("sawtooth")'),
                duration=2.0
            ),
            FadeIn(
                target=PianoRoll(
                    notes=[0, 2, 4, 5],
                    scale="C:major",
                    octave=4,
                    color="#5cb3ff"
                ),
                duration=2.0
            )
        ]
    ),
    
    Scene(
        name="octave_down",
        duration=12,
        voiceover="The octave function shifts notes down. Octave 2 moves everything two octaves lower, into bass range.",
        audio=[
            video.audio.play(
                pattern='note("0").scale("C:major").octave(2).s("sawtooth")',
                pattern_mode="js",
                start_after=3.0,
                fade_out=0.3,
                duration=7.0,
                pattern_cycles=3,
            ),
        ],
        visuals=[
            Write(
                target=CodeBlock(code='note("0").octave(2)'),
                duration=2.0
            ),
            FadeIn(
                target=PianoRoll(
                    notes=[0],
                    scale="C:major",
                    octave=2,
                    color="#FF6B6B",
                    show_octave_label=True
                ),
                duration=2.0
            ),
            FadeIn(
                target=FrequencySpectrum(
                    show_bass_range=True,
                    bass_highlight=True
                ),
                duration=3.0
            )
        ]
    ),
    
    Scene(
        name="stack_together",
        duration=15,
        voiceover="Stack combines multiple patterns. The melody plays in the middle register while the bass anchors below.",
        audio=[
            video.audio.play(
                pattern='stack(note("0 2 4 5").scale("C:major").s("sawtooth"), note("0").scale("C:major").octave(2).s("sawtooth"))',
                pattern_mode="js",
                start_after=3.5,
                fade_out=0.4,
                duration=10.0,
                pattern_cycles=3,
            ),
        ],
        visuals=[
            Write(
                target=CodeBlock(code='stack(\n  note("0 2 4 5").s("sawtooth"),\n  note("0").octave(2).s("sawtooth")\n)'),
                duration=3.0
            ),
            FadeIn(
                target=PianoRoll(
                    notes=[0, 2, 4, 5],  # melody
                    scale="C:major",
                    octave=4,
                    color="#5cb3ff",
                    show_layer_label="Melody"
                ),
                duration=2.0
            ),
            FadeIn(
                target=PianoRoll(
                    notes=[0],  # bass
                    scale="C:major",
                    octave=2,
                    color="#FF6B6B",
                    show_layer_label="Bass",
                    position_below=True
                ),
                duration=2.0
            ),
            FadeIn(
                target=FrequencySpectrum(
                    show_both_ranges=True
                ),
                duration=3.0
            )
        ]
    )
]


class Lesson02BassScene(DeclarativeScene):
    video = video
