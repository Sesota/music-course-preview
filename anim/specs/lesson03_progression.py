"""Declarative runtime spec for Lesson 03 Step 04: Chord Progressions."""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from anim.animation_constants import Typography
from anim.video_dsl import Audio, DeclarativeScene, Scene, Video, Write
from anim.video_dsl.components import CodeBlock, SignalTimeline, Subtitle, Title

video = Video(
    title="Lesson 03 · Harmony · Step 04: Chord Progressions",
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
        name="progression",
        duration=18,
        voiceover="Progressions move between chords. The I-V-vi-IV pattern is a classic pop sequence.",
        audio=[
            video.audio.play(
                pattern='stack(note("<0 4 5 3>").s("sine").gain(0.35), note("<2 6 0 5>").s("sine").gain(0.35), note("<4 1 2 0>").s("sine").gain(0.35)).scale("C:major").room(0.4).slow(2)',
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
                    text="Chord Progression",
                    font_size=Typography.SECTION,
                    color="#58C4DD",
                    ref_name="prog_title",
                ),
                duration=1.2,
            ),
            Write(
                target=Subtitle(
                    text="I-V-vi-IV in C major",
                    color="#AAAAAA",
                    ref_name="prog_subtitle",
                ),
                duration=0.8,
            ),
            Write(
                target=SignalTimeline(
                    cycles=4,
                    patterns=["I", "V", "vi", "IV"],
                    width=8.5,
                    height=1.8,
                    ref_name="prog_timeline",
                    layout_role="main",
                ),
                duration=1.6,
            ),
            Write(
                target=CodeBlock(
                    code='stack(\n  note("<0 4 5 3>"),\n  note("<2 6 0 5>"),\n  note("<4 1 2 0>")\n)\n  .scale("C:major")\n  .slow(2)',
                    font_size=19,
                    position="DOWN",
                    ref_name="prog_code",
                ),
                duration=1.6,
            ),
        ],
    ),
]


class Lesson03ProgressionScene(DeclarativeScene):
    """Runtime wrapper for lesson03_progression spec."""

    video = video
