"""Declarative runtime spec for Lesson 02 Sound Lab: Building a Piano."""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from anim.animation_constants import Typography
from anim.video_dsl import Audio, DeclarativeScene, Scene, Video, Write, FadeIn
from anim.video_dsl.components import CodeBlock, Subtitle, Title

video = Video(
    title="Lesson 02 · Sound Lab · Build a Piano",
    duration=22,
    pattern="",
    audio=Audio(
        pattern_file="",
        voiceover_service="gtts",
        gain=-6.0,
    ),
)

video.scenes = [
    # Scene 1: Raw triangle wave
    Scene(
        name="raw_wave",
        duration=8,
        voiceover="Start with a triangle wave. It's smooth but needs shaping.",
        audio=[
            video.audio.play(
                pattern='note("c4 e4 g4 c5").s("triangle").gain(0.5)',
                pattern_mode="js",
                sync_with="voiceover_end",
                pattern_cps=0.5,
                start_after=1.5,
                fade_out=0.3,
                duration=5.0,
                pattern_cycles=2,
            ),
        ],
        visuals=[
            Write(
                target=Title(
                    text="Building a Piano Sound",
                    font_size=Typography.SECTION,
                    color="#58C4DD",
                    ref_name="piano_title",
                ),
                duration=1.0,
            ),
            Write(
                target=Subtitle(
                    text="Step 1: Start with triangle wave",
                    color="#AAAAAA",
                    ref_name="step1_sub",
                ),
                duration=0.6,
            ),
            Write(
                target=CodeBlock(
                    code='note("c4 e4 g4").s("triangle")',
                    font_size=24,
                    position="CENTER",
                    ref_name="raw_code",
                    layout_role="main",
                ),
                duration=1.0,
            ),
        ],
    ),
    # Scene 2: Add ADSR
    Scene(
        name="add_adsr",
        duration=8,
        voiceover="Add fast attack and quick decay for that percussive piano character.",
        audio=[
            video.audio.play(
                pattern='note("c4 e4 g4 c5").s("triangle").attack(0.01).decay(0.3).sustain(0.2).release(0.5).gain(0.5)',
                pattern_mode="js",
                sync_with="voiceover_end",
                pattern_cps=0.5,
                start_after=1.5,
                fade_out=0.3,
                duration=5.0,
                pattern_cycles=2,
            ),
        ],
        visuals=[
            Write(
                target=Subtitle(
                    text="Step 2: Shape with ADSR envelope",
                    color="#FFD93D",
                    ref_name="step2_sub",
                ),
                duration=0.6,
            ),
            Write(
                target=CodeBlock(
                    code='note("c4 e4 g4").s("triangle")\n  .attack(0.01)   // Fast start\n  .decay(0.3)     // Quick fade\n  .sustain(0.2)   // Low sustain\n  .release(0.5)   // Medium release',
                    font_size=20,
                    position="CENTER",
                    ref_name="adsr_code",
                    layout_role="main",
                ),
                duration=1.2,
            ),
        ],
    ),
    # Scene 3: Add filter
    Scene(
        name="add_filter",
        duration=6,
        voiceover="Finally, add a filter to warm it up. Your custom piano is ready!",
        audio=[
            video.audio.play(
                pattern='note("c4 e4 g4 c5 g4 e4").s("triangle").attack(0.01).decay(0.3).sustain(0.2).release(0.5).lpf(2000).gain(0.5)',
                pattern_mode="js",
                sync_with="voiceover_end",
                pattern_cps=0.6,
                start_after=1.0,
                fade_out=0.5,
                duration=4.0,
                pattern_cycles=2,
            ),
        ],
        visuals=[
            Write(
                target=Subtitle(
                    text="Step 3: Add filter for warmth",
                    color="#4ECDC4",
                    ref_name="step3_sub",
                ),
                duration=0.6,
            ),
            Write(
                target=CodeBlock(
                    code='// Your custom piano!\nnote("c4 e4 g4").s("triangle")\n  .attack(0.01).decay(0.3)\n  .sustain(0.2).release(0.5)\n  .lpf(2000)',
                    font_size=20,
                    position="CENTER",
                    ref_name="final_code",
                    layout_role="main",
                ),
                duration=1.0,
            ),
        ],
    ),
]


class Lesson02PianoScene(DeclarativeScene):
    """Runtime wrapper for lesson02_piano spec."""

    video = video
