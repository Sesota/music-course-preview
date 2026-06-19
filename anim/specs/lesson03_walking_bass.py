"""Declarative runtime spec for Lesson 03 Step 06: Walking Bass."""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from anim.animation_constants import Typography
from anim.video_dsl import Audio, DeclarativeScene, Scene, Video, Write
from anim.video_dsl.components import CodeBlock, SignalTimeline, Subtitle, Title

video = Video(
    title="Lesson 03 · Harmony · Step 06: Walking Bass",
    duration=18,
    pattern="",
    audio=Audio(
        pattern_file="",
        voiceover_service="gtts",
        gain=-6.0,
    ),
)

video.scenes = [
    Scene(
        name="walking_bass",
        duration=18,
        voiceover="Walking bass lines move through chord tones to create forward motion.",
        audio=[
            video.audio.play(
                pattern='stack(stack(note("<0 4 5 3>").s("sine").gain(0.3), note("<2 6 0 5>").s("sine").gain(0.3), note("<4 1 2 0>").s("sine").gain(0.3)).room(0.4).slow(2), note("<0 1 2 3> <4 5 6 4> <5 6 0 5> <3 4 5 3>").s("triangle").add(-12).gain(0.6).cutoff(900).slow(2)).scale("C:major")',
                pattern_mode="js",
                sync_with="voiceover_end",
                pattern_cps=0.5,
                start_after=2.0,
                fade_out=0.3,
                duration=12.0,
                pattern_cycles=4,
            ),
        ],
        visuals=[
            Write(
                target=Title(
                    text="Walking Bass",
                    font_size=Typography.SECTION,
                    color="#58C4DD",
                    ref_name="walk_title",
                ),
                duration=1.2,
            ),
            Write(
                target=Subtitle(
                    text="Stepwise motion between chords",
                    color="#AAAAAA",
                    ref_name="walk_subtitle",
                ),
                duration=0.8,
            ),
            Write(
                target=SignalTimeline(
                    cycles=4,
                    patterns=["0-1-2-3", "4-5-6-4", "5-6-0-5", "3-4-5-3"],
                    width=8.7,
                    height=1.8,
                    ref_name="walk_timeline",
                    layout_role="main",
                ),
                duration=1.6,
            ),
            Write(
                target=CodeBlock(
                    code='note("<0 1 2 3> <4 5 6 4> <5 6 0 5> <3 4 5 3>")\n  .add(-12)\n  .slow(2)',
                    font_size=18,
                    position="DOWN",
                    ref_name="walk_code",
                ),
                duration=1.6,
            ),
        ],
    ),
]


class Lesson03WalkingBassScene(DeclarativeScene):
    """Runtime wrapper for lesson03_walking_bass spec."""

    video = video
