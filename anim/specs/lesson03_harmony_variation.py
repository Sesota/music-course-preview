"""Declarative runtime spec for Lesson 03 Step 10: Variation & Probability."""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from anim.animation_constants import Typography
from anim.video_dsl import Audio, DeclarativeScene, Scene, Video, Write
from anim.video_dsl.components import CodeBlock, ProbabilityGrid, Subtitle, Title

video = Video(
    title="Lesson 03 · Harmony · Step 10: Variation",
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
        name="variation",
        duration=20,
        voiceover="Probability keeps harmony alive by adding occasional variations.",
        audio=[
            video.audio.play(
                pattern='stack(stack(note("<0> <3> <1> <4>").s("sine").gain(0.3), note("<2> <5> <3> <6>").s("sine").gain(0.3), note("<4> <7> <5> <1>").s("sine").gain(0.3), note("<6> <2> <0> <3>").s("sine").gain(0.25)).scale("C:major").room(0.5).slow(2).sometimesBy(0.3, x => x.add(7)), note("<0 2 4 6 4 2> <3 5 7 2 7 5> <1 3 5 0 5 3> <4 6 1 3 1 6>").scale("C:major").s("triangle").gain(0.5).cutoff(3000).degradeBy(0.15).sometimesBy(0.2, x => x.rev), note("<0 1 2 3> <3 4 5 3> <1 2 3 1> <4 5 6 4>").scale("C:major").s("sine").add(-12).gain(0.6).sometimes(x => x.add(-12)))',
                pattern_mode="js",
                sync_with="voiceover_end",
                pattern_cps=0.55,
                start_after=2.0,
                fade_out=0.3,
                duration=14.0,
                pattern_cycles=4,
            ),
        ],
        visuals=[
            Write(
                target=Title(
                    text="Variation & Probability",
                    font_size=Typography.SECTION,
                    color="#58C4DD",
                    ref_name="var_title",
                ),
                duration=1.2,
            ),
            Write(
                target=Subtitle(
                    text="Let randomness add life",
                    color="#AAAAAA",
                    ref_name="var_subtitle",
                ),
                duration=0.8,
            ),
            Write(
                target=ProbabilityGrid(
                    steps=8,
                    probabilities=[1.0, 0.3, 1.0, 0.5, 1.0, 0.2, 1.0, 0.4],
                    width=7.5,
                    height=2.0,
                    show_percentages=True,
                    ref_name="var_grid",
                    layout_role="main",
                ),
                duration=1.6,
            ),
            Write(
                target=CodeBlock(
                    code='sometimesBy(0.3, x => x.add(7))\n.degradeBy(0.15)\n.sometimesBy(0.2, x => x.rev)',
                    font_size=18,
                    position="DOWN",
                    ref_name="var_code",
                ),
                duration=1.6,
            ),
        ],
    ),
]


class Lesson03HarmonyVariationScene(DeclarativeScene):
    """Runtime wrapper for lesson03_harmony_variation spec."""

    video = video
