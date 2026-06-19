"""Declarative runtime spec for Lesson 03 Step 01: Your First Chord."""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from anim.animation_constants import Typography
from anim.video_dsl import Audio, DeclarativeScene, Scene, Video, Write
from anim.video_dsl.components import CodeBlock, PianoRoll, Subtitle, Title, PatternText, NoteNumberLine

video = Video(
    title="Lesson 03 · Harmony · Step 01: Your First Chord",
    duration=14,
    pattern="",
    audio=Audio(
        pattern_file="",
        voiceover_service="gtts",
        gain=-6.0,
    ),
)

video.scenes = [
    Scene(
        name="triad",
        duration=14,
        voiceover="Triads are the simplest chords: three notes from the scale played together.",
        audio=[
            video.audio.play(
                # Use triangle synth with piano-like ADSR for clear chord tones
                pattern='note("c4 e4 g4").s("triangle").attack(0.01).decay(0.3).sustain(0.3).release(0.5)',
                pattern_mode="js",
                sync_with="voiceover_end",
                pattern_cps=0.5,
                start_after=0.5,
                fade_out=0.5,
                duration=10.0,
                pattern_cycles=3,
            ),
        ],
        visuals=[
            Write(
                target=Title(
                    text="Your First Chord",
                    font_size=Typography.SECTION,
                    color="#58C4DD",
                    ref_name="triad_title",
                ),
                duration=1.2,
            ),
            Write(
                target=Subtitle(
                    text="C major triad: 0-2-4",
                    color="#FFFF00",
                    ref_name="triad_subtitle",
                ),
                duration=0.8,
            ),
            Write(
                target=NoteNumberLine(
                    range_start=-2,
                    range_end=8,
                    height=4.5,
                    show_piano=False,
                    show_labels=True,
                    ref_name="note_sidebar",
                    position="LEFT",
                ),
                duration=0.5,
            ),
            Write(
                target=PianoRoll(
                    notes=[
                        (0, 0.0, 2.0),
                        (2, 0.0, 2.0),
                        (4, 0.0, 2.0),
                    ],
                    width=8.5,
                    height=4.5,
                    time_range=(0, 2),
                    pitch_range=(-2, 8),
                    show_piano_keys=False,
                    color_scheme="gradient",
                    ref_name="triad_roll",
                ),
                duration=1.8,
            ),
            Write(
                target=CodeBlock(
                    code='note("c4 e4 g4")\n  .s("triangle")\n  .attack(0.01)\n  .decay(0.3)',
                    font_size=22,
                    position="DOWN",
                    ref_name="triad_code",
                ),
                duration=1.6,
            ),
        ],
    ),
]


class Lesson03TriadScene(DeclarativeScene):
    """Runtime wrapper for lesson03_triad spec."""

    video = video
