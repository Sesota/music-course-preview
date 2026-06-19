"""Declarative runtime spec for Lesson 01's mini-notation walkthrough."""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from animation_constants import ReferencePattern, Typography
from video_dsl import (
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
from anim.reference_scene_utils import build_reference_debug_overlay
from video_dsl.components import (
    Title,
    Subtitle,
    PatternText,
    PatternBreakdown,
    MiniNotationComparison,
    LinearTimeline,
    LayerDotReveal,
    PlayheadSweep,
    BeatStrip,
    BeatSymbols,
    BeatPlayback,
    CycleDivisionBar,
)

MULTIPLICATION_PATTERN = "bd*4"
REST_PATTERN = "~ sn ~ sn"
BRACKET_PATTERN = "[hh hh hh hh] [~ hh] ~ [hh:1]"

# Debug overlay for the multiplication example (placed top-left)
_mult_overlay = build_reference_debug_overlay("multiply_pattern", MULTIPLICATION_PATTERN, None)

video = Video(
    title="Lesson 01 · Mini-Notation",
    duration=58,
    pattern=ReferencePattern.MINI_NOTATION,
    audio=Audio(
        pattern_file="lesson01_reference_pattern.wav",
        voiceover_service="gtts",
        gain=-6.0,
    ),
)

video.scenes = [
    Scene(
        name="intro",
        duration=6,
        voiceover="Mini-notation is Strudel's shortcut language. A few symbols describe entire grooves.",
        visuals=[
            Write(
                target=Title(
                    text="Mini-Notation Building Blocks",
                    font_size=Typography.SECTION,
                    color="WHITE",
                    ref_name="mini_title",
                ),
                duration=1.0,
            ),
            Write(
                target=Subtitle(
                    text="*, ~, [] turn short code into full cycles",
                    color="#BBBBBB",
                    ref_name="mini_subtitle",
                ),
                duration=1.0,
            ),
            FadeOut(target="mini_title", duration=0.6),
            FadeOut(target="mini_subtitle", duration=0.6),
        ],
    ),
    Scene(
        name="multiply_pattern",
        duration=7,
        voiceover="Let's start with the multiplication operator. bd times four creates four evenly spaced kicks.",
        visuals=[
            FadeIn(
                target=_mult_overlay,
                duration=0.2,
            ),
            FadeIn(
                target=PatternText(
                    text=f'"{MULTIPLICATION_PATTERN}"',
                    font_size=46,
                    color="#FAD02C",
                    ref_name="mult_pattern",
                ),
                duration=0.8,
            ),
            FadeIn(
                target=PatternBreakdown(
                    items=[
                        {"text": '"bd"', "label": "sound", "color": "#7AD66C", "monospace": True},
                        {"text": "*", "label": "multiply", "color": "#FF6F61", "weight": "bold"},
                        {"text": "4", "label": "times", "color": "#FFB347", "weight": "bold"},
                    ],
                    ref_name="mult_breakdown",
                ),
                duration=1.2,
            ),
            FadeOut(
                target=_mult_overlay,
                duration=0.2,
            ),
        ],
    ),
    Scene(
        name="multiply_timeline",
        duration=9,
        voiceover="On the timeline you can see those four kicks covering one full cycle.",
        visuals=[
            Create(
                target=LinearTimeline(
                    pattern=MULTIPLICATION_PATTERN,
                    width=ReferencePattern.TIMELINE_WIDTH,
                    height=ReferencePattern.TIMELINE_HEIGHT,
                    ref_name="mult_timeline",
                ),
                duration=2.0,
            ),
            Animate(
                target=LayerDotReveal(
                    pattern=MULTIPLICATION_PATTERN,
                    dots_ref="mult_timeline_dots",
                    height=ReferencePattern.TIMELINE_HEIGHT,
                ),
                duration=3.0,
            ),
            FadeIn(
                target=PlayheadSweep(
                    mode="linear",
                    action="create",
                    ref_name="mult_playhead",
                    linear_width=ReferencePattern.LINEAR_PLAYHEAD_WIDTH,
                    linear_height=ReferencePattern.LINEAR_PLAYHEAD_HEIGHT,
                ),
                duration=0.3,
            ),
        ],
    ),
    Scene(
        name="multiply_playback",
        duration=6,
        voiceover="Each pass through the cycle hits the same four spots.",
        audio=[
            video.audio.play(
                start_after=0.0,
                fade_out=0.2,
                duration=4.0,
            )
        ],
        visuals=[
            Animate(
                target=PlayheadSweep(
                    mode="linear",
                    action="sweep",
                    playhead_ref="mult_playhead",
                    timeline_ref="mult_timeline",
                    dots_ref="mult_timeline_dots",
                    pattern=MULTIPLICATION_PATTERN,
                ),
                duration=4.0,
            ),
        ],
    ),
    Scene(
        name="multiply_comparison",
        duration=6,
        voiceover="Multiply by two, four, or eight and you simply pack more events into the same loop.",
        visuals=[
            FadeIn(
                target=MiniNotationComparison(
                    items=[
                        {"pattern": "bd*2", "events": 2},
                        {"pattern": "bd*4", "events": 4},
                        {"pattern": "bd*8", "events": 8},
                    ],
                    ref_name="mult_comparison",
                ),
                duration=1.0,
            ),
        ],
    ),
    Scene(
        name="rests_intro",
        duration=7,
        voiceover="The tilde character is a rest. It keeps the timing but leaves silence in that slot.",
        visuals=[
            Write(
                target=Title(
                    text="Mini-Notation: Rests (~)",
                    font_size=Typography.SECTION,
                    color="#58C4DD",
                    ref_name="rests_title",
                ),
                duration=1.0,
            ),
            FadeIn(
                target=PatternText(
                    text=f'"{REST_PATTERN}"',
                    font_size=44,
                    color="#FAD02C",
                    ref_name="rests_pattern",
                ),
                duration=0.8,
            ),
        ],
    ),
    Scene(
        name="rests_layout",
        duration=9,
        voiceover="Beats two and four have snares, while one and three are true rests.",
        visuals=[
            Create(
                target=BeatStrip(
                    width=10,
                    beats=4,
                    color="WHITE",
                    ref_name="rest_strip",
                ),
                duration=1.2,
            ),
            FadeIn(
                target=BeatSymbols(
                    strip_ref="rest_strip",
                    symbols=[
                        {"label": "~", "kind": "rest"},
                        {"label": "sn", "kind": "sound", "color": "#7AD66C"},
                        {"label": "~", "kind": "rest"},
                        {"label": "sn", "kind": "sound", "color": "#7AD66C"},
                    ],
                    ref_name="rest_symbols",
                ),
                duration=1.0,
            ),
            FadeIn(
                target=BeatPlayback(
                    action="create",
                    strip_ref="rest_strip",
                    ref_name="rest_indicator",
                    color="#FF7E5F",
                ),
                duration=0.5,
            ),
        ],
    ),
    Scene(
        name="rests_playback",
        duration=7,
        voiceover="Watch how the playhead glides over the silences but really accents the snares.",
        audio=[
            video.audio.play(
                start_after=0.0,
                fade_out=0.2,
                duration=5.0,
            )
        ],
        visuals=[
            Animate(
                target=BeatPlayback(
                    action="play",
                    strip_ref="rest_strip",
                    symbols_ref="rest_symbols",
                    ref_name="rest_indicator",
                    cycles=1,
                ),
                duration=5.0,
            ),
        ],
    ),
    Scene(
        name="brackets_intro",
        duration=7,
        voiceover="Square brackets split the cycle into equal chunks so you can layer different ideas side by side.",
        visuals=[
            Write(
                target=Title(
                    text="Mini-Notation: Grouping []",
                    font_size=Typography.SECTION,
                    color="#58C4DD",
                    ref_name="brackets_title",
                ),
                duration=1.0,
            ),
            FadeIn(
                target=PatternText(
                    text=f'"{BRACKET_PATTERN}"',
                    font_size=34,
                    color="#FAD02C",
                    ref_name="brackets_pattern",
                ),
                duration=0.8,
            ),
        ],
    ),
    Scene(
        name="brackets_division",
        duration=9,
        voiceover="Each bracket claims a quarter of the cycle. Label them and you can see the structure clearly.",
        visuals=[
            Create(
                target=CycleDivisionBar(
                    segments=["[hh hh hh hh]", "[~ hh]", "~", "[hh:1]"],
                    ref_name="cycle_division",
                    top_label="Cycle split into quarters",
                ),
                duration=2.0,
            ),
        ],
    ),
    Scene(
        name="brackets_zoom",
        duration=9,
        voiceover="Zoom into the first bracket and it subdivides again, giving four fast hi-hats inside one quarter.",
        visuals=[
            FadeOut(target="cycle_division", duration=0.6),
            Write(
                target=Subtitle(
                    text="Inside [hh hh hh hh]",
                    color="#FFB347",
                    position="UP",
                    ref_name="zoom_title",
                ),
                duration=0.8,
            ),
            Create(
                target=BeatStrip(
                    width=10,
                    beats=4,
                    color="#7AD66C",
                    ref_name="zoom_strip",
                ),
                duration=1.2,
            ),
            FadeIn(
                target=BeatSymbols(
                    strip_ref="zoom_strip",
                    symbols=[
                        {"label": "hh", "kind": "sound", "color": "#7AD66C"},
                        {"label": "hh", "kind": "sound", "color": "#7AD66C"},
                        {"label": "hh", "kind": "sound", "color": "#7AD66C"},
                        {"label": "hh", "kind": "sound", "color": "#7AD66C"},
                    ],
                ),
                duration=1.0,
            ),
        ],
    ),
]


class Lesson01MiniNotationScene(DeclarativeScene):
    """Runtime Manim scene that executes the declarative spec for mini-notation."""

    video = video
