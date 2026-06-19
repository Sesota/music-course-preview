"""Declarative runtime spec for Lesson 02's Scales visualization.

Shows how scales filter the chromatic scale to create musically coherent patterns.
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
    ScaleGrid,
    CodeBlock,
    PianoRoll,
)

video = Video(
    title="Lesson 02 · Scales as Filters",
    duration=45,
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
        voiceover="A scale filters which notes sound good together.",
        visuals=[
            Write(
                target=Title(
                    text="Scales as Filters",
                    font_size=Typography.SECTION,
                    color="#4CAF50",
                    ref_name="scale_title",
                ),
                duration=1.5,
            ),
            Write(
                target=Subtitle(
                    text="Constraining the chromatic scale",
                    color="#BBBBBB",
                    ref_name="scale_subtitle",
                ),
                duration=1.0,
            ),
        ],
    ),
    Scene(
        name="chromatic_grid",
        duration=10,
        voiceover="Here's a grid of all twelve chromatic notes across three octaves. "
                  "All dots are gray and inactive.",
        visuals=[
            FadeOut(target="scale_title", duration=0.5),
            FadeOut(target="scale_subtitle", duration=0.5),
            # Show full chromatic grid (all inactive)
            Create(
                target=ScaleGrid(
                    scale="C:chromatic",  # Special case: show all
                    octaves=3,
                    width=9.0,
                    height=5.0,
                    active_color="#4CAF50",
                    inactive_color="#333333",
                    inactive_opacity=1.0,  # Show all equally
                    ref_name="chromatic_grid",
                ),
                duration=3.0,
            ),
        ],
    ),
    Scene(
        name="major_scale_filter",
        duration=12,
        voiceover="When we apply the C major scale, only certain dots light up in green. "
                  "The others fade to ten percent opacity. "
                  "These are the notes that sound good together.",
        visuals=[
            # Transform to major scale
            FadeOut(target="chromatic_grid", duration=0.5),
            FadeIn(
                target=ScaleGrid(
                    scale="C:major",
                    octaves=3,
                    width=9.0,
                    height=5.0,
                    active_color="#4CAF50",
                    inactive_color="#333333",
                    inactive_opacity=0.1,
                    ref_name="major_grid",
                ),
                duration=2.5,
            ),
            # Show code
            Write(
                target=CodeBlock(
                    code='.scale("C:major")',
                    font_size=32,
                    color="#4CAF50",
                    position="DOWN",
                    ref_name="scale_code",
                ),
                duration=1.5,
            ),
        ],
    ),
    Scene(
        name="scale_mapping",
        duration=12,
        voiceover="Your numbers map to scale degrees. "
                  "When you write note zero, one, two, three, four, "
                  "they snap to the nearest active notes: C, D, E, F, G.",
        audio=[
            video.audio.play(
                pattern='note("0 1 2 3 4").scale("C:major").s("piano")',
                pattern_mode="js",
                start_after=2.5,
                fade_out=0.3,
                duration=8.0,
                pattern_cycles=2,
            ),
        ],
        visuals=[
            FadeOut(target="major_grid", duration=0.5),
            FadeOut(target="scale_code", duration=0.5),
            # Show piano roll with scale-quantized notes
            Write(
                target=CodeBlock(
                    code='note("0 1 2 3 4").scale("C:major")',
                    font_size=28,
                    ref_name="quantize_code",
                ),
                duration=1.5,
            ),
            FadeIn(
                target=PianoRoll(
                    notes=[
                        (0, 0.0, 0.8),  # 0 -> C
                        (2, 1.0, 0.8),  # 1 -> D (snaps to scale degree 1)
                        (4, 2.0, 0.8),  # 2 -> E (snaps to scale degree 2)
                        (5, 3.0, 0.8),  # 3 -> F (snaps to scale degree 3)
                        (7, 4.0, 0.8),  # 4 -> G (snaps to scale degree 4)
                    ],
                    width=8.0,
                    height=4.0,
                    time_range=(0, 5),
                    pitch_range=(-2, 10),
                    show_piano_keys=True,
                    color_scheme="gradient",
                    ref_name="quantized_roll",
                ),
                duration=2.5,
            ),
        ],
    ),
    Scene(
        name="scale_comparison",
        duration=11,
        voiceover="Same pattern, different scale, different mood. "
                  "On the left, C major sounds bright. "
                  "On the right, C minor sounds darker. "
                  "Note number two shifts down to E-flat in minor.",
        visuals=[
            FadeOut(target="quantize_code", duration=0.5),
            FadeOut(target="quantized_roll", duration=0.5),
            # Split screen title
            Write(
                target=Title(
                    text="Major vs Minor",
                    font_size=Typography.EXPLANATION,
                    color="#FFFF00",
                    ref_name="comparison_title",
                ),
                duration=1.0,
            ),
            # Show both scales side by side
            FadeIn(
                target=ScaleGrid(
                    scale="C:major",
                    octaves=2,
                    width=4.0,
                    height=4.0,
                    active_color="#4CAF50",
                    inactive_color="#333333",
                    inactive_opacity=0.1,
                    ref_name="major_comparison",
                ),
                duration=2.0,
            ),
            FadeIn(
                target=ScaleGrid(
                    scale="C:minor",
                    octaves=2,
                    width=4.0,
                    height=4.0,
                    active_color="#3B8FD8",
                    inactive_color="#333333",
                    inactive_opacity=0.1,
                    ref_name="minor_comparison",
                ),
                duration=2.0,
            ),
        ],
    ),
]


class Lesson02ScalesScene(DeclarativeScene):
    """Runtime wrapper for lesson02_scales spec."""

    video = video
