"""Declarative runtime spec for Lesson 02 Sound Lab: Waveform Basics."""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from anim.animation_constants import Typography
from anim.video_dsl import Audio, DeclarativeScene, Scene, Video, Write, FadeIn, FadeOut
from anim.video_dsl.components import CodeBlock, OscilloscopeView, Subtitle, Title

video = Video(
    title="Lesson 02 · Sound Lab · Waveforms",
    duration=32,
    pattern="",
    audio=Audio(
        pattern_file="",
        voiceover_service="gtts",
        gain=-6.0,
    ),
)

video.scenes = [
    # Scene 1: Intro
    Scene(
        name="waveform_intro",
        duration=5,
        voiceover="Every synth sound starts with a waveform - the shape of the sound wave.",
        visuals=[
            Write(
                target=Title(
                    text="The Four Basic Waveforms",
                    font_size=Typography.SECTION,
                    color="#58C4DD",
                    ref_name="wave_title",
                ),
                duration=1.2,
            ),
            Write(
                target=Subtitle(
                    text="Your raw materials for building sounds",
                    color="#AAAAAA",
                    ref_name="wave_subtitle",
                ),
                duration=0.8,
            ),
        ],
    ),
    # Scene 2: Sine wave
    Scene(
        name="sine_wave",
        duration=6,
        voiceover="Sine is the purest wave. Smooth and gentle, with no overtones.",
        audio=[
            video.audio.play(
                pattern='note("c4").s("sine").gain(0.5).attack(0.01).decay(0.1).sustain(0.8).release(0.3)',
                pattern_mode="js",
                sync_with="voiceover_start",
                pattern_cps=0.3,
                start_after=1.5,
                fade_out=0.3,
                duration=4.0,
                pattern_cycles=2,
            ),
        ],
        visuals=[
            FadeIn(
                target=OscilloscopeView(
                    waveform="sine",
                    cycles_shown=2.0,
                    width=7.0,
                    height=2.5,
                    wave_color="#58C4DD",
                    ref_name="sine_scope",
                    layout_role="main",
                ),
                duration=1.0,
            ),
            Write(
                target=CodeBlock(
                    code='.s("sine")  // Pure, smooth tone',
                    font_size=22,
                    position="DOWN",
                    ref_name="sine_code",
                ),
                duration=0.8,
            ),
        ],
    ),
    # Scene 3: Triangle wave
    Scene(
        name="triangle_wave",
        duration=6,
        voiceover="Triangle is softer and warmer. Great for pads and gentle leads.",
        audio=[
            video.audio.play(
                pattern='note("c4").s("triangle").gain(0.5).attack(0.01).decay(0.1).sustain(0.8).release(0.3)',
                pattern_mode="js",
                sync_with="voiceover_start",
                pattern_cps=0.3,
                start_after=1.5,
                fade_out=0.3,
                duration=4.0,
                pattern_cycles=2,
            ),
        ],
        visuals=[
            FadeOut(target="sine_scope", duration=0.5),
            FadeOut(target="sine_code", duration=0.3),
            FadeIn(
                target=OscilloscopeView(
                    waveform="triangle",
                    cycles_shown=2.0,
                    width=7.0,
                    height=2.5,
                    wave_color="#4ECDC4",
                    ref_name="triangle_scope",
                    layout_role="main",
                ),
                duration=1.0,
            ),
            Write(
                target=CodeBlock(
                    code='.s("triangle")  // Soft, warm tone',
                    font_size=22,
                    position="DOWN",
                    ref_name="triangle_code",
                ),
                duration=0.8,
            ),
        ],
    ),
    # Scene 4: Sawtooth wave
    Scene(
        name="sawtooth_wave",
        duration=6,
        voiceover="Sawtooth is bright and buzzy. Rich in harmonics, perfect for leads and brass.",
        audio=[
            video.audio.play(
                pattern='note("c4").s("sawtooth").gain(0.4).attack(0.01).decay(0.1).sustain(0.8).release(0.3)',
                pattern_mode="js",
                sync_with="voiceover_start",
                pattern_cps=0.3,
                start_after=1.5,
                fade_out=0.3,
                duration=4.0,
                pattern_cycles=2,
            ),
        ],
        visuals=[
            FadeOut(target="triangle_scope", duration=0.5),
            FadeOut(target="triangle_code", duration=0.3),
            FadeIn(
                target=OscilloscopeView(
                    waveform="sawtooth",
                    cycles_shown=2.0,
                    width=7.0,
                    height=2.5,
                    wave_color="#FF6B6B",
                    ref_name="saw_scope",
                    layout_role="main",
                ),
                duration=1.0,
            ),
            Write(
                target=CodeBlock(
                    code='.s("sawtooth")  // Bright, buzzy tone',
                    font_size=22,
                    position="DOWN",
                    ref_name="saw_code",
                ),
                duration=0.8,
            ),
        ],
    ),
    # Scene 5: Square wave
    Scene(
        name="square_wave",
        duration=6,
        voiceover="Square is hollow and punchy. Classic for bass and retro sounds.",
        audio=[
            video.audio.play(
                pattern='note("c4").s("square").gain(0.4).attack(0.01).decay(0.1).sustain(0.8).release(0.3)',
                pattern_mode="js",
                sync_with="voiceover_start",
                pattern_cps=0.3,
                start_after=1.5,
                fade_out=0.3,
                duration=4.0,
                pattern_cycles=2,
            ),
        ],
        visuals=[
            FadeOut(target="saw_scope", duration=0.5),
            FadeOut(target="saw_code", duration=0.3),
            FadeIn(
                target=OscilloscopeView(
                    waveform="square",
                    cycles_shown=2.0,
                    width=7.0,
                    height=2.5,
                    wave_color="#FFD93D",
                    ref_name="square_scope",
                    layout_role="main",
                ),
                duration=1.0,
            ),
            Write(
                target=CodeBlock(
                    code='.s("square")  // Hollow, punchy tone',
                    font_size=22,
                    position="DOWN",
                    ref_name="square_code",
                ),
                duration=0.8,
            ),
        ],
    ),
    # Scene 6: Summary
    Scene(
        name="summary",
        duration=3,
        voiceover="Each waveform has its own character. Choose based on the sound you want.",
        visuals=[
            FadeOut(target="square_scope", duration=0.5),
            FadeOut(target="square_code", duration=0.3),
            Write(
                target=Title(
                    text="Sine → Triangle → Sawtooth → Square",
                    font_size=32,
                    color="#58C4DD",
                    ref_name="summary_title",
                ),
                duration=1.0,
            ),
            Write(
                target=Subtitle(
                    text="Pure → Soft → Bright → Hollow",
                    color="#AAAAAA",
                    ref_name="summary_sub",
                ),
                duration=0.8,
            ),
        ],
    ),
]


class Lesson02WaveformsScene(DeclarativeScene):
    """Runtime wrapper for lesson02_waveforms spec."""

    video = video
