"""Declarative runtime spec for Lesson 02 Sound Lab: Filters."""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from anim.animation_constants import Typography
from anim.video_dsl import Audio, DeclarativeScene, Scene, Video, Write, FadeIn, FadeOut
from anim.video_dsl.components import CodeBlock, LowPassFilterView, Subtitle, Title

video = Video(
    title="Lesson 02 · Sound Lab · Filters",
    duration=35,
    pattern="",
    audio=Audio(
        pattern_file="",
        voiceover_service="gtts",
        gain=-6.0,
    ),
)

video.scenes = [
    # Scene 1: What is a filter?
    Scene(
        name="filter_intro",
        duration=8,
        voiceover="Filters sculpt your sound by removing frequencies. A low-pass filter lets low frequencies through and cuts the highs.",
        visuals=[
            Write(
                target=Title(
                    text="Low-Pass Filter",
                    font_size=Typography.SECTION,
                    color="#4ECDC4",
                    ref_name="filter_title",
                ),
                duration=1.2,
            ),
            Write(
                target=Subtitle(
                    text="Remove brightness, keep the warmth",
                    color="#AAAAAA",
                    ref_name="filter_subtitle",
                ),
                duration=0.8,
            ),
            FadeIn(
                target=LowPassFilterView(
                    cutoff=800,
                    resonance=0.0,
                    width=9.0,
                    height=3.5,
                    pass_color="#4ECDC4",
                    cut_color="#FF6B6B",
                    ref_name="lpf_diagram",
                    layout_role="main",
                ),
                duration=2.0,
            ),
        ],
    ),
    # Scene 2: High cutoff (bright)
    Scene(
        name="high_cutoff",
        duration=8,
        voiceover="High cutoff frequency lets all the brightness through. At 5000 Hz, you hear the full character of the sawtooth wave.",
        audio=[
            video.audio.play(
                pattern='note("c4 e4 g4 c5").s("sawtooth").lpf(5000).attack(0.01).decay(0.2).sustain(0.5).release(0.3).gain(0.4)',
                pattern_mode="js",
                sync_with="voiceover_start",
                pattern_cps=0.5,
                start_after=2.0,
                fade_out=0.3,
                duration=5.0,
                pattern_cycles=3,
            ),
        ],
        visuals=[
            FadeOut(target="filter_title", duration=0.3),
            FadeOut(target="filter_subtitle", duration=0.3),
            FadeOut(target="lpf_diagram", duration=0.5),
            Write(
                target=Title(
                    text="High Cutoff: Bright",
                    font_size=Typography.SECTION,
                    color="#4ECDC4",
                    ref_name="high_title",
                ),
                duration=0.8,
            ),
            FadeIn(
                target=LowPassFilterView(
                    cutoff=5000,
                    resonance=0.0,
                    width=9.0,
                    height=3.5,
                    pass_color="#4ECDC4",
                    cut_color="#555555",
                    ref_name="lpf_high",
                    layout_role="main",
                ),
                duration=1.5,
            ),
            Write(
                target=CodeBlock(
                    code='.lpf(5000)  // High cutoff = bright',
                    font_size=22,
                    position="DOWN",
                    ref_name="high_code",
                ),
                duration=0.8,
            ),
        ],
    ),
    # Scene 3: Low cutoff (muffled)
    Scene(
        name="low_cutoff",
        duration=8,
        voiceover="Low cutoff removes the brightness. At 400 Hz, the sound becomes muffled and warm, like listening through a wall.",
        audio=[
            video.audio.play(
                pattern='note("c4 e4 g4 c5").s("sawtooth").lpf(400).attack(0.01).decay(0.2).sustain(0.5).release(0.3).gain(0.5)',
                pattern_mode="js",
                sync_with="voiceover_start",
                pattern_cps=0.5,
                start_after=2.0,
                fade_out=0.3,
                duration=5.0,
                pattern_cycles=3,
            ),
        ],
        visuals=[
            FadeOut(target="high_title", duration=0.3),
            FadeOut(target="lpf_high", duration=0.5),
            FadeOut(target="high_code", duration=0.3),
            Write(
                target=Title(
                    text="Low Cutoff: Muffled",
                    font_size=Typography.SECTION,
                    color="#FF6B6B",
                    ref_name="low_title",
                ),
                duration=0.8,
            ),
            FadeIn(
                target=LowPassFilterView(
                    cutoff=400,
                    resonance=0.0,
                    width=9.0,
                    height=3.5,
                    pass_color="#4ECDC4",
                    cut_color="#FF6B6B",
                    ref_name="lpf_low",
                    layout_role="main",
                ),
                duration=1.5,
            ),
            Write(
                target=CodeBlock(
                    code='.lpf(400)   // Low cutoff = muffled',
                    font_size=22,
                    position="DOWN",
                    ref_name="low_code",
                ),
                duration=0.8,
            ),
        ],
    ),
    # Scene 4: Resonance
    Scene(
        name="resonance",
        duration=11,
        voiceover="Resonance boosts frequencies near the cutoff, creating a vowel-like character. It adds expression and movement to your filter.",
        audio=[
            video.audio.play(
                pattern='note("c4 e4 g4 c5").s("sawtooth").lpf(800).lpq(8).attack(0.01).decay(0.2).sustain(0.5).release(0.3).gain(0.4)',
                pattern_mode="js",
                sync_with="voiceover_start",
                pattern_cps=0.5,
                start_after=2.0,
                fade_out=0.3,
                duration=7.0,
                pattern_cycles=4,
            ),
        ],
        visuals=[
            FadeOut(target="low_title", duration=0.3),
            FadeOut(target="lpf_low", duration=0.5),
            FadeOut(target="low_code", duration=0.3),
            Write(
                target=Title(
                    text="Resonance: Add Character",
                    font_size=Typography.SECTION,
                    color="#FFD93D",
                    ref_name="res_title",
                ),
                duration=0.8,
            ),
            FadeIn(
                target=LowPassFilterView(
                    cutoff=800,
                    resonance=0.8,
                    width=9.0,
                    height=3.5,
                    pass_color="#4ECDC4",
                    cut_color="#FF6B6B",
                    ref_name="lpf_res",
                    layout_role="main",
                ),
                duration=1.5,
            ),
            Write(
                target=CodeBlock(
                    code='.lpf(800)   // Cutoff frequency\n.lpq(8)     // Resonance boost',
                    font_size=22,
                    position="DOWN",
                    ref_name="res_code",
                ),
                duration=0.8,
            ),
        ],
    ),
]


class Lesson02FiltersScene(DeclarativeScene):
    """Runtime wrapper for lesson02_filters spec."""

    video = video
