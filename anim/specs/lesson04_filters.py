"""Declarative runtime spec for Lesson 04 Step 02: Filters."""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from anim.animation_constants import Typography
from anim.video_dsl import Audio, DeclarativeScene, Scene, Video, Write
from anim.video_dsl.components import CodeBlock, Subtitle, Title, WaveformAutomation

video = Video(
    title="Lesson 04 · Sound Design · Step 02: Filters",
    duration=16,
    pattern="",
    audio=Audio(
        pattern_file="",
        voiceover_service="gtts",
        gain=-6.0,
    ),
)

video.scenes = [
    Scene(
        name="filters",
        duration=16,
        voiceover="Filters shape brightness. A moving cutoff sweeps between dark and bright.",
        audio=[
            video.audio.play(
                pattern='note("0 2 4 5 7 5 4 2").scale("C:major").s("sawtooth").cutoff(sine.range(400, 3000).slow(4)).gain(0.6)',
                pattern_mode="js",
                sync_with="voiceover_end",
                pattern_cps=0.6,
                start_after=2.0,
                fade_out=0.3,
                duration=10.0,
                pattern_cycles=4,
            ),
        ],
        visuals=[
            Write(
                target=Title(
                    text="Filter Sweeps",
                    font_size=Typography.SECTION,
                    color="#FF6B6B",
                    ref_name="filter_title",
                ),
                duration=1.2,
            ),
            Write(
                target=Subtitle(
                    text="Cutoff controls brightness",
                    color="#AAAAAA",
                    ref_name="filter_subtitle",
                ),
                duration=0.8,
            ),
            Write(
                target=WaveformAutomation(
                    signal_type="sine",
                    range_min=400,
                    range_max=3000,
                    duration=4.0,
                    width=8.2,
                    height=2.0,
                    label="cutoff (Hz)",
                    color="#FF6B6B",
                    show_range_lines=True,
                    ref_name="filter_wave",
                    layout_role="main",
                ),
                duration=2.0,
            ),
            Write(
                target=CodeBlock(
                    code='cutoff(sine.range(400, 3000).slow(4))',
                    font_size=20,
                    position="DOWN",
                    ref_name="filter_code",
                ),
                duration=1.6,
            ),
        ],
    ),
]


class Lesson04FiltersScene(DeclarativeScene):
    """Runtime wrapper for lesson04_filters spec."""

    video = video
