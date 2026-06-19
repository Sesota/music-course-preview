"""Declarative spec for Lesson 02: ADSR Envelope Education.

This spec creates a comprehensive ADSR educational video using the DSL,
featuring:
1. Introduction to ADSR concept
2. Visual demonstration of wave × envelope multiplication  
3. Live oscilloscope with ADSR modulation
4. Percussive vs Pad comparison

Audio uses actual Strudel patterns so students can reproduce sounds in REPL.
"""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from anim.animation_constants import Typography
from anim.video_dsl import (
    Audio,
    AudioPlayback,
    DeclarativeScene,
    Scene,
    Video,
    Write,
    Create,
    FadeIn,
    FadeOut,
    Animate,
)
from anim.video_dsl.components import (
    Title,
    Subtitle,
    CodeBlock,
    ADSREnvelope,
    LiveOscilloscope,
    ADSRWaveMultiplication,
    PercussiveVsPadComparison,
)

# ============================================================================
# Strudel patterns for ADSR demonstrations
# Students can copy these into the REPL to hear the exact sounds
# ============================================================================
PATTERNS = {
    # Basic sine with default envelope
    "basic_sine": 's("triangle").note("a3")',
    
    # Percussive: fast attack, quick decay, no sustain
    "percussive": 's("triangle").note("a3").attack(0.01).decay(0.2).sustain(0).release(0.1)',
    
    # Pad: slow attack, long sustain, gradual release
    "pad": 's("triangle").note("a3").attack(0.8).decay(0.3).sustain(0.7).release(1.0)',
    
    # Pluck: medium attack, medium decay, low sustain
    "pluck": 's("triangle").note("a3").attack(0.05).decay(0.4).sustain(0.3).release(0.3)',
}

# ============================================================================
# Video definition
# ============================================================================
video = Video(
    title="Lesson 02 · Sound Lab · ADSR: The Shape of Sound",
    duration=120,  # ~2 minutes total
    pattern=PATTERNS["basic_sine"],
    audio=Audio(
        pattern_file="",
        voiceover_service="gtts",
        gain=-6.0,
    ),
)

# ============================================================================
# Scene 1: Introduction - What is ADSR?
# ============================================================================
intro_scene = Scene(
    name="adsr_intro",
    duration=25,
    voiceover=(
        "Every musical sound has a shape in time. "
        "A piano key struck hard fades quickly. "
        "A violin note swells slowly and sustains. "
        "This shape is called the ADSR envelope. "
        "A D S R stands for Attack, Decay, Sustain, and Release. "
        "These four stages control how loud a sound is from start to finish."
    ),
    visuals=[
        Write(
            target=Title(
                text="ADSR: The Shape of Sound",
                font_size=Typography.TITLE,
                color="#FFD93D",
                ref_name="intro_title",
            ),
            duration=1.5,
        ),
        FadeIn(
            target=Subtitle(
                text="Attack · Decay · Sustain · Release",
                font_size=Typography.SUBTITLE,
                color="#AAAAAA",
                ref_name="intro_subtitle",
            ),
            duration=0.8,
        ),
        Create(
            target=ADSREnvelope(
                attack=0.1,
                decay=0.2,
                sustain=0.6,
                release=0.3,
                width=10.0,
                height=4.0,
                show_labels=True,
                show_values=True,
                ref_name="intro_envelope",
            ),
            duration=2.0,
        ),
    ],
)

# ============================================================================
# Scene 2: The Math - Wave × Envelope = Result
# ============================================================================
math_scene = Scene(
    name="adsr_math",
    duration=30,
    voiceover=(
        "Here's the key insight: ADSR is just multiplication. "
        "Take any waveform, like a sine wave. "
        "Multiply it by the envelope curve. "
        "The result is a wave whose amplitude changes over time. "
        "During attack, the wave grows from nothing to full size. "
        "During decay, it shrinks to the sustain level. "
        "During sustain, it holds steady. "
        "During release, it fades to silence."
    ),
    audio=[
        video.audio.play(
            pattern=PATTERNS["pluck"],
            pattern_mode="js",
            sync_with="voiceover_start",
            start_after=5.0,
            duration=8.0,
            fade_out=0.5,
        ),
    ],
    visuals=[
        Write(
            target=Title(
                text="ADSR = Amplitude × Time",
                font_size=Typography.SECTION,
                color="#58C4DD",
                position="UP",
                ref_name="math_title",
            ),
            duration=1.0,
        ),
        Create(
            target=ADSRWaveMultiplication(
                waveform="sine",
                frequency=4.0,
                total_time=4.0,
                attack=0.3,
                decay=0.4,
                sustain=0.6,
                release=1.0,
                show_labels=True,
                show_operators=True,
                ref_name="wave_mult",
            ),
            duration=2.0,
        ),
        Animate(
            target=ADSRWaveMultiplication(
                waveform="sine",
                frequency=4.0,
                total_time=4.0,
                attack=0.3,
                decay=0.4,
                sustain=0.6,
                release=1.0,
                ref_name="wave_mult",
            ),
            duration=8.0,
        ),
    ],
)

# ============================================================================
# Scene 3: Live Oscilloscope Demo
# ============================================================================
oscilloscope_scene = Scene(
    name="adsr_oscilloscope",
    duration=25,
    voiceover=(
        "Now let's see this on a real oscilloscope. "
        "The waveform moves continuously, just like what your speaker does. "
        "Watch the wave's height change as the ADSR envelope progresses. "
        "This is exactly what you hear when you play the pattern."
    ),
    audio=[
        video.audio.play(
            pattern=PATTERNS["pluck"],
            pattern_mode="js",
            sync_with="voiceover_end",
            start_after=0.5,
            duration=10.0,
            fade_out=0.5,
        ),
    ],
    visuals=[
        Write(
            target=Title(
                text="Live Oscilloscope View",
                font_size=Typography.SECTION,
                color="#00FF00",
                position="UP",
                ref_name="scope_title",
            ),
            duration=1.0,
        ),
        Create(
            target=LiveOscilloscope(
                waveform="sine",
                frequency=2.0,
                width=12.0,
                height=5.0,
                wave_color="#00FF00",
                adsr_attack=0.3,
                adsr_decay=0.4,
                adsr_sustain=0.6,
                adsr_release=1.0,
                ref_name="live_scope",
            ),
            duration=1.5,
        ),
        Animate(
            target=LiveOscilloscope(
                waveform="sine",
                frequency=2.0,
                adsr_attack=0.3,
                adsr_decay=0.4,
                adsr_sustain=0.6,
                adsr_release=1.0,
                ref_name="live_scope",
            ),
            duration=10.0,
        ),
    ],
)

# ============================================================================
# Scene 4: Percussive vs Pad Comparison
# ============================================================================
comparison_scene = Scene(
    name="adsr_comparison",
    duration=30,
    voiceover=(
        "Different ADSR settings create completely different instruments. "
        "Let's compare a percussive sound with a pad sound, using the exact same waveform. "
        "The percussive sound hits hard and fades fast, like a drum or plucked string. "
        "The pad sound swells slowly and sustains, like strings or a synth pad. "
        "Same waveform, completely different character, just by changing ADSR."
    ),
    audio=[
        # Play percussive first
        video.audio.play(
            pattern=PATTERNS["percussive"],
            pattern_mode="js",
            sync_with="voiceover_start",
            start_after=8.0,
            duration=4.0,
            fade_out=0.3,
        ),
        # Then pad
        video.audio.play(
            pattern=PATTERNS["pad"],
            pattern_mode="js",
            sync_with="voiceover_start",
            start_after=14.0,
            duration=6.0,
            fade_out=0.5,
        ),
    ],
    visuals=[
        Write(
            target=Title(
                text="Percussive vs Pad",
                font_size=Typography.SECTION,
                color="#FF6B6B",
                position="UP",
                ref_name="comp_title",
            ),
            duration=1.0,
        ),
        Create(
            target=PercussiveVsPadComparison(
                waveform="sine",
                perc_attack=0.01,
                perc_decay=0.2,
                perc_sustain=0.0,
                perc_release=0.1,
                pad_attack=0.8,
                pad_decay=0.3,
                pad_sustain=0.7,
                pad_release=1.2,
                show_descriptions=True,
                ref_name="comparison",
            ),
            duration=2.0,
        ),
        Animate(
            target=PercussiveVsPadComparison(
                waveform="sine",
                ref_name="comparison",
            ),
            duration=12.0,
        ),
    ],
)

# ============================================================================
# Scene 5: Conclusion with code examples
# ============================================================================
conclusion_scene = Scene(
    name="adsr_conclusion",
    duration=20,
    voiceover=(
        "Now you understand the shape of sound. "
        "In Strudel, you control ADSR with attack, decay, sustain, and release parameters. "
        "Try these patterns in the REPL to hear the difference yourself!"
    ),
    visuals=[
        Write(
            target=Title(
                text="Shape Your Sound with ADSR!",
                font_size=Typography.SECTION,
                color="#FFD93D",
                position="UP",
                ref_name="conclusion_title",
            ),
            duration=1.0,
        ),
        FadeIn(
            target=CodeBlock(
                code=f'''// Percussive (drum-like)
{PATTERNS["percussive"]}

// Pad (sustained)
{PATTERNS["pad"]}

// Pluck (guitar-like)
{PATTERNS["pluck"]}''',
                language="javascript",
                font_size=20,
                ref_name="code_examples",
            ),
            duration=1.5,
        ),
    ],
)

# ============================================================================
# Assemble video
# ============================================================================
video.scenes = [
    intro_scene,
    math_scene,
    oscilloscope_scene,
    comparison_scene,
    conclusion_scene,
]


class Lesson02ADSRScene(DeclarativeScene):
    """Runtime wrapper for lesson02_adsr_dsl spec."""

    video = video
