"""Declarative runtime spec for Lesson 04 Step 08: Genre Recipes."""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from anim.animation_constants import Typography
from anim.video_dsl import Audio, DeclarativeScene, Scene, Video, Write
from anim.video_dsl.components import CodeBlock, SignalTimeline, Subtitle, Title

video = Video(
    title="Lesson 04 · Sound Design · Step 08: Genre Recipes",
    duration=20,
    pattern="",
    audio=Audio(
        pattern_file="",
        voiceover_service="gtts",
        gain=-6.0,
    ),
)

video.scenes = [
    Scene(
        name="genre_recipes",
        duration=20,
        voiceover="Different genres use different tone recipes. Swap scales, waveforms, and filters.",
        audio=[
            video.audio.play(
                pattern='stack(note("0 1 4 5 7 5 4 1").scale("C:phrygian").s("sawtooth").cutoff(2200).resonance(4).room(0.3).gain(0.55), note("0 0 0 5").scale("C:minor").s("square").add(-12).cutoff(saw.range(300, 900).slow(2)).resonance(3).shape(0.3).gain(0.7), note("0 0 3 2").scale("C:minor").s("square").add(-12).cutoff(1200).resonance(5).shape(0.6).gain(0.6))',
                pattern_mode="js",
                sync_with="voiceover_end",
                pattern_cps=0.7,
                start_after=2.0,
                fade_out=0.3,
                duration=14.0,
                pattern_cycles=4,
            ),
        ],
        visuals=[
            Write(
                target=Title(
                    text="Genre Recipes",
                    font_size=Typography.SECTION,
                    color="#58C4DD",
                    ref_name="genre_title",
                ),
                duration=1.2,
            ),
            Write(
                target=Subtitle(
                    text="Swap scales + filters",
                    color="#AAAAAA",
                    ref_name="genre_subtitle",
                ),
                duration=0.8,
            ),
            Write(
                target=SignalTimeline(
                    cycles=3,
                    patterns=["Phrygian lead", "Techno bass", "Metal drone"],
                    width=8.6,
                    height=1.8,
                    ref_name="genre_timeline",
                    layout_role="main",
                ),
                duration=1.6,
            ),
            Write(
                target=CodeBlock(
                    code='scale("C:phrygian")\ncutoff(2200)\nshape(0.6)',
                    font_size=20,
                    position="DOWN",
                    ref_name="genre_code",
                ),
                duration=1.6,
            ),
        ],
    ),
]


class Lesson04GenreRecipesScene(DeclarativeScene):
    """Runtime wrapper for lesson04_genre_recipes spec."""

    video = video
