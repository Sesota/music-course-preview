"""Declarative runtime spec for Lesson 02's Pitch Introduction.

Visualizes how notes are numbers and how pitch relates to vertical position.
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
    NoteNumberLine,
    CodeBlock,
    PianoRoll,
)

video = Video(
    title="Lesson 02 · Understanding Pitch",
    duration=30,
    pattern="",  # Melodic content, not rhythmic
    audio=Audio(
        pattern_file="",  # Will use synthesized tones
        voiceover_service="gtts",
        gain=-6.0,
    ),
)

video.scenes = [
    Scene(
        name="intro",
        duration=6,
        voiceover="In Strudel, notes are numbers. Zero is middle C.",
        visuals=[
            Write(
                target=Title(
                    text="Notes as Numbers",
                    font_size=Typography.SECTION,
                    color="#58C4DD",
                    ref_name="pitch_title",
                ),
                duration=1.0,
            ),
            Write(
                target=Subtitle(
                    text="0 = Middle C",
                    color="#FFFF00",
                    ref_name="pitch_subtitle",
                ),
                duration=1.0,
            ),
            FadeOut(target="pitch_title", duration=0.6),
            FadeOut(target="pitch_subtitle", duration=0.6),
        ],
    ),
    Scene(
        name="number_line",
        duration=8,
        voiceover="Numbers zero through twelve appear with labels. "
                  "Light up keys as numbers highlight: zero maps to C, two to D, four to E.",
        visuals=[
            # Create number line
            Create(
                target=NoteNumberLine(
                    range_start=0,
                    range_end=12,
                    height=5.0,
                    show_piano=False,
                    show_labels=True,
                    ref_name="number_line",
                ),
                duration=2.5,
            ),
            # Highlight specific notes
            FadeIn(
                target=NoteNumberLine(
                    range_start=0,
                    range_end=12,
                    height=5.0,
                    show_piano=False,
                    show_labels=False,
                    highlight_notes=[0, 2, 4],
                    color="#4CAF50",
                    ref_name="highlights",
                ),
                duration=1.5,
            ),
        ],
    ),
    Scene(
        name="playing_notes",
        duration=8,
        voiceover="Each number converts to a colored dot. "
                  "Dots trace a path: zero, two, four, five, seven - an ascending melody.",
        audio=[
            video.audio.play(
                pattern='note("0 2 4 5 7").s("piano")',
                pattern_mode="js",
                start_after=2.0,
                fade_out=0.3,
                duration=5.0,
                pattern_cycles=2,
            ),
        ],
        visuals=[
            # Show code
            Write(
                target=CodeBlock(
                    code='note("0 2 4 5 7")',
                    language="javascript",
                    font_size=28,
                    ref_name="code_01",
                ),
                duration=1.5,
            ),
            # Create piano roll
            FadeIn(
                target=PianoRoll(
                    notes=[
                        (0, 0.0, 0.8),  # C
                        (2, 1.0, 0.8),  # D
                        (4, 2.0, 0.8),  # E
                        (5, 3.0, 0.8),  # F
                        (7, 4.0, 0.8),  # G
                    ],
                    width=8.0,
                    height=4.0,
                    time_range=(0, 5),
                    pitch_range=(-2, 10),
                    show_piano_keys=True,
                    color_scheme="gradient",
                    ref_name="piano_roll_01",
                ),
                duration=2.0,
            ),
        ],
    ),
    Scene(
        name="negative_numbers",
        duration=8,
        voiceover="Negative numbers go below middle C. "
                  "New dots appear going down: zero, minus two, minus five.",
        audio=[
            video.audio.play(
                pattern='note("0 -2 -5").s("piano")',
                pattern_mode="js",
                start_after=2.0,
                fade_out=0.3,
                duration=5.0,
                pattern_cycles=2,
            ),
        ],
        visuals=[
            # Update code
            FadeOut(target="code_01", duration=0.5),
            Write(
                target=CodeBlock(
                    code='note("0 -2 -5")',
                    language="javascript",
                    font_size=28,
                    ref_name="code_02",
                ),
                duration=1.0,
            ),
            # Update piano roll
            FadeOut(target="piano_roll_01", duration=0.5),
            FadeIn(
                target=PianoRoll(
                    notes=[
                        (0, 0.0, 0.8),   # C
                        (-2, 1.0, 0.8),  # Bb
                        (-5, 2.0, 0.8),  # G
                    ],
                    width=8.0,
                    height=4.0,
                    time_range=(0, 3),
                    pitch_range=(-8, 4),
                    show_piano_keys=True,
                    color_scheme="gradient",
                    ref_name="piano_roll_02",
                ),
                duration=2.0,
            ),
        ],
    ),
]


class Lesson02PitchIntroScene(DeclarativeScene):
    """Runtime wrapper for lesson02_pitch_intro spec."""

    video = video
