"""Declarative runtime spec for Lesson 04 Step 09: Complete Sound Stack."""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from anim.animation_constants import Typography
from anim.video_dsl import Audio, DeclarativeScene, Scene, Video, Write
from anim.video_dsl.components import CodeBlock, LayerStack, Subtitle, Title

video = Video(
    title="Lesson 04 · Sound Design · Step 09: Complete Stack",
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
        name="sound_stack",
        duration=20,
        voiceover="Stacking pad, bass, and lead layers creates a full sound design palette.",
        audio=[
            video.audio.play(
                pattern='stack(note("0 2 4").scale("C:major").s("sine").gain(0.25).room(0.5).slow(2), note("0 2 4").scale("C:major").s("triangle").gain(0.2).cutoff(1600).room(0.5).slow(2), note("<0 0 5 0>").scale("C:minor").s("square").add(-12).cutoff(700).resonance(2).shape(0.2).gain(0.6).slow(2), note("<0 2 4 7> <9 7 5 4>").scale("C:dorian").s("sawtooth").cutoff(sine.range(1200, 2600).slow(4)).resonance(3).shape(0.15).gain(0.5).pan(sine.range(0.3, 0.7).slow(4)))',
                pattern_mode="js",
                sync_with="voiceover_end",
                pattern_cps=0.6,
                start_after=2.0,
                fade_out=0.3,
                duration=14.0,
                pattern_cycles=4,
            ),
        ],
        visuals=[
            Write(
                target=Title(
                    text="Complete Sound Stack",
                    font_size=Typography.SECTION,
                    color="#58C4DD",
                    ref_name="stack_title",
                ),
                duration=1.2,
            ),
            Write(
                target=Subtitle(
                    text="Pad + Bass + Lead",
                    color="#AAAAAA",
                    ref_name="stack_subtitle",
                ),
                duration=0.8,
            ),
            Write(
                target=LayerStack(
                    layers=[
                        ("Pad", "#58C4DD"),
                        ("Bass", "#FF6B6B"),
                        ("Lead", "#FFFF00"),
                    ],
                    width=7.8,
                    layer_height=0.9,
                    ref_name="stack_layers",
                    layout_role="main",
                ),
                duration=1.6,
            ),
            Write(
                target=CodeBlock(
                    code='stack(pad, bass, lead)\n  .cutoff(...)\n  .pan(...)',
                    font_size=20,
                    position="DOWN",
                    ref_name="stack_code",
                ),
                duration=1.6,
            ),
        ],
    ),
]


class Lesson04SoundStackScene(DeclarativeScene):
    """Runtime wrapper for lesson04_sound_stack spec."""

    video = video
