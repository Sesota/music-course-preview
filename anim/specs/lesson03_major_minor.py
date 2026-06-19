"""Declarative runtime spec for Lesson 03 Step 02: Major vs Minor."""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from anim.animation_constants import Typography
from anim.video_dsl import Audio, DeclarativeScene, Scene, Video, Write
from anim.video_dsl.components import CodeBlock, SignalTimeline, Subtitle, Title

video = Video(
    title="Lesson 03 · Harmony · Step 02: Major vs Minor",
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
        name="major_minor",
        duration=16,
        voiceover="Major and minor chords use the same pattern, but a different middle note changes the mood.",
        audio=[
            video.audio.play(
                pattern='stack(note("0 2 4").scale("C:major").s("triangle").gain(0.5), note("0 2 4").scale("C:minor").s("triangle").gain(0.5).late(2))',
                pattern_mode="js",
                sync_with="voiceover_end",
                pattern_cps=0.5,
                start_after=2.0,
                fade_out=0.3,
                duration=10.0,
                pattern_cycles=4,
            ),
        ],
        visuals=[
            Write(
                target=Title(
                    text="Major vs Minor",
                    font_size=Typography.SECTION,
                    color="#58C4DD",
                    ref_name="mm_title",
                ),
                duration=1.2,
            ),
            Write(
                target=Subtitle(
                    text="Same shape, different feeling",
                    color="#AAAAAA",
                    ref_name="mm_subtitle",
                ),
                duration=0.8,
            ),
            Write(
                target=SignalTimeline(
                    cycles=4,
                    patterns=["C major", "C minor"],
                    width=8.5,
                    height=1.8,
                    ref_name="mm_timeline",
                    layout_role="main",
                ),
                duration=1.6,
            ),
            Write(
                target=CodeBlock(
                    code='stack(\n  note("0 2 4").scale("C:major"),\n  note("0 2 4").scale("C:minor").late(2)\n)',
                    font_size=20,
                    position="DOWN",
                    ref_name="mm_code",
                ),
                duration=1.6,
            ),
        ],
    ),
]


class Lesson03MajorMinorScene(DeclarativeScene):
    """Runtime wrapper for lesson03_major_minor spec."""

    video = video
