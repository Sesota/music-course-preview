"""Declarative runtime spec for Lesson 02 Sound Lab: ADSR Envelope."""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from anim.animation_constants import Typography
from anim.video_dsl import Audio, DeclarativeScene, Scene, Video, Write, FadeIn, FadeOut
from anim.video_dsl.components import ADSREnvelope, CodeBlock, Subtitle, Title

video = Video(
    title="Lesson 02 · Sound Lab · ADSR Envelope",
    duration=30,
    pattern="",
    audio=Audio(
        pattern_file="",
        voiceover_service="gtts",
        gain=-6.0,
    ),
)

video.scenes = [
    # Scene 1: Introduce ADSR concept
    Scene(
        name="adsr_intro",
        duration=8,
        voiceover="ADSR shapes how a sound evolves over time. Attack, Decay, Sustain, Release - four stages that define the character of any sound.",
        visuals=[
            Write(
                target=Title(
                    text="ADSR: Shape Your Sound",
                    font_size=Typography.SECTION,
                    color="#FFD93D",
                    ref_name="adsr_title",
                ),
                duration=1.2,
            ),
            Write(
                target=Subtitle(
                    text="Attack · Decay · Sustain · Release",
                    color="#AAAAAA",
                    ref_name="adsr_subtitle",
                ),
                duration=0.8,
            ),
            FadeIn(
                target=ADSREnvelope(
                    attack=0.15,
                    decay=0.2,
                    sustain=0.6,
                    release=0.25,
                    width=9.0,
                    height=3.5,
                    show_labels=True,
                    show_values=True,
                    ref_name="adsr_diagram",
                    layout_role="main",
                ),
                duration=2.0,
            ),
        ],
    ),
    # Scene 2: Percussive sound (fast attack)
    Scene(
        name="percussive",
        duration=10,
        voiceover="Fast attack makes percussive sounds. The sound hits instantly like a piano hammer striking a string.",
        audio=[
            video.audio.play(
                pattern='note("c4 e4 g4 c5").s("triangle").attack(0.01).decay(0.3).sustain(0.2).release(0.4).gain(0.5)',
                pattern_mode="js",
                sync_with="voiceover_end",
                pattern_cps=0.5,
                start_after=2.0,
                fade_out=0.3,
                duration=6.0,
                pattern_cycles=3,
            ),
        ],
        visuals=[
            FadeOut(target="adsr_title", duration=0.3),
            FadeOut(target="adsr_subtitle", duration=0.3),
            FadeOut(target="adsr_diagram", duration=0.5),
            Write(
                target=Title(
                    text="Percussive: Fast Attack",
                    font_size=Typography.SECTION,
                    color="#FF6B6B",
                    ref_name="perc_title",
                ),
                duration=0.8,
            ),
            FadeIn(
                target=ADSREnvelope(
                    attack=0.01,
                    decay=0.3,
                    sustain=0.2,
                    release=0.4,
                    width=9.0,
                    height=3.5,
                    show_labels=True,
                    show_values=True,
                    ref_name="perc_adsr",
                    layout_role="main",
                ),
                duration=1.5,
            ),
            Write(
                target=CodeBlock(
                    code='.attack(0.01)  // Instant hit\n.decay(0.3)    // Quick fade\n.sustain(0.2)  // Low hold',
                    font_size=20,
                    position="DOWN",
                    ref_name="perc_code",
                ),
                duration=1.2,
            ),
        ],
    ),
    # Scene 3: Pad sound (slow attack)
    Scene(
        name="pad",
        duration=12,
        voiceover="Slow attack creates pads that swell in gently. The sound builds gradually like strings or a choir.",
        audio=[
            video.audio.play(
                pattern='note("c4 e4 g4").s("triangle").attack(0.8).decay(0.2).sustain(0.7).release(1.0).gain(0.5)',
                pattern_mode="js",
                sync_with="voiceover_end",
                pattern_cps=0.25,
                start_after=2.0,
                fade_out=0.5,
                duration=8.0,
                pattern_cycles=2,
            ),
        ],
        visuals=[
            FadeOut(target="perc_title", duration=0.3),
            FadeOut(target="perc_adsr", duration=0.5),
            FadeOut(target="perc_code", duration=0.3),
            Write(
                target=Title(
                    text="Pad: Slow Attack",
                    font_size=Typography.SECTION,
                    color="#4ECDC4",
                    ref_name="pad_title",
                ),
                duration=0.8,
            ),
            FadeIn(
                target=ADSREnvelope(
                    attack=0.8,
                    decay=0.2,
                    sustain=0.7,
                    release=1.0,
                    width=9.0,
                    height=3.5,
                    show_labels=True,
                    show_values=True,
                    ref_name="pad_adsr",
                    layout_role="main",
                ),
                duration=1.5,
            ),
            Write(
                target=CodeBlock(
                    code='.attack(0.8)   // Slow swell\n.sustain(0.7)  // High hold\n.release(1.0)  // Long fade',
                    font_size=20,
                    position="DOWN",
                    ref_name="pad_code",
                ),
                duration=1.2,
            ),
        ],
    ),
]


class Lesson02ADSRScene(DeclarativeScene):
    """Runtime wrapper for lesson02_adsr spec."""

    video = video
