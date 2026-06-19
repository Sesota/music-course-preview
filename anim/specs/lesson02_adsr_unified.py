"""
Unified ADSR educational video with voiceover and synthesized audio.

Combines all ADSR concepts into one cohesive ~2-3 minute video:
1. Introduction - What is ADSR?
2. The Math - Wave × Envelope = Result
3. Live Demo - See it on a moving oscilloscope
4. Comparison - Percussive vs Pad sounds
5. Musical Application - Different instruments

Audio is synthesized and synced with visualizations so viewers
can HEAR what they SEE.
"""

from manim import *
from manim_voiceover import VoiceoverScene
from manim_voiceover.services.gtts import GTTSService
import numpy as np
import os
import sys
import tempfile
from scipy.io import wavfile

# Add parent directories to path for imports
_SPEC_DIR = os.path.dirname(os.path.abspath(__file__))
_ANIM_DIR = os.path.dirname(_SPEC_DIR)
_PROJECT_ROOT = os.path.dirname(_ANIM_DIR)
sys.path.insert(0, _ANIM_DIR)
sys.path.insert(0, _PROJECT_ROOT)

# Import shared debug overlay helpers for consistency across all animations
from reference_scene_utils import (
    show_debug_overlay,
    update_debug_overlay,
    hide_debug_overlay,
)


def generate_adsr_tone(
    duration: float,
    frequency: float = 440.0,
    attack: float = 0.1,
    decay: float = 0.1,
    sustain_level: float = 0.7,
    release: float = 0.2,
    waveform: str = "sine",
    sample_rate: int = 44100,
) -> str:
    """Generate a tone with ADSR envelope and save to temp file.
    
    Returns path to the generated WAV file.
    """
    num_samples = int(duration * sample_rate)
    t = np.linspace(0, duration, num_samples, endpoint=False)
    
    # Generate waveform
    if waveform == "sine":
        wave = np.sin(2 * np.pi * frequency * t)
    elif waveform == "triangle":
        wave = 2 * np.abs(2 * (frequency * t - np.floor(frequency * t + 0.5))) - 1
    elif waveform == "sawtooth":
        wave = 2 * (frequency * t - np.floor(0.5 + frequency * t))
    elif waveform == "square":
        wave = np.sign(np.sin(2 * np.pi * frequency * t))
    else:
        wave = np.sin(2 * np.pi * frequency * t)
    
    # Calculate ADSR envelope
    envelope = np.zeros(num_samples)
    sustain_start = attack + decay
    release_start = duration - release
    
    for i, time in enumerate(t):
        if time < attack:
            # Attack phase
            envelope[i] = time / attack if attack > 0 else 1.0
        elif time < sustain_start:
            # Decay phase
            progress = (time - attack) / decay if decay > 0 else 1.0
            envelope[i] = 1.0 - progress * (1.0 - sustain_level)
        elif time < release_start:
            # Sustain phase
            envelope[i] = sustain_level
        else:
            # Release phase
            progress = (time - release_start) / release if release > 0 else 1.0
            envelope[i] = sustain_level * (1.0 - min(progress, 1.0))
    
    # Apply envelope
    audio = wave * envelope * 0.5  # 0.5 for headroom
    
    # Convert to 16-bit PCM
    audio_int = np.int16(audio * 32767)
    
    # Save to temp file
    temp_file = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
    wavfile.write(temp_file.name, sample_rate, audio_int)
    
    return temp_file.name


def generate_comparison_tones(duration: float = 4.0) -> tuple:
    """Generate percussive and pad tones for comparison section."""
    
    # Percussive: fast attack, quick decay, no sustain
    perc_path = generate_adsr_tone(
        duration=duration,
        frequency=440.0,
        attack=0.01,
        decay=0.3,
        sustain_level=0.0,
        release=0.1,
        waveform="sine",
    )
    
    # Pad: slow attack, high sustain, long release  
    pad_path = generate_adsr_tone(
        duration=duration,
        frequency=440.0,
        attack=0.8,
        decay=0.3,
        sustain_level=0.7,
        release=1.0,
        waveform="sine",
    )
    
    return perc_path, pad_path


class ADSRUnified(VoiceoverScene):
    """Complete ADSR educational video with voiceover."""

    def construct(self):
        # Setup voiceover
        self.set_speech_service(GTTSService(lang="en", tld="com"))

        # === PART 1: Introduction ===
        self.intro_section()

        # === PART 2: The Math (Wave × Envelope) ===
        self.math_section()

        # === PART 3: Live Oscilloscope Demo ===
        self.oscilloscope_section()

        # === PART 4: Percussive vs Pad Comparison ===
        self.comparison_section()

        # === PART 5: Conclusion ===
        self.conclusion_section()

    def intro_section(self):
        """Introduce ADSR concept with the four stages."""
        
        # DEBUG: Show section info
        debug = show_debug_overlay(self, "1. INTRO", "Title")
        
        with self.voiceover(
            text="Every musical sound has a shape in time. "
                 "A piano key struck hard fades quickly. "
                 "A violin note swells slowly and sustains. "
                 "This shape is called the ADSR envelope."
        ) as tracker:
            # Title
            title = Text("ADSR: The Shape of Sound", font_size=48, color=YELLOW)
            self.play(Write(title), run_time=1.5)
            self.wait(tracker.duration - 1.5)

        self.play(title.animate.scale(0.6).to_edge(UP, buff=0.3))
        
        # DEBUG: Update for letters section
        debug = update_debug_overlay(self, debug, "1. INTRO", "ADSR Letters")

        # Show the four letters
        letters = VGroup(
            Text("A", font_size=72, color=GREEN),
            Text("D", font_size=72, color=TEAL),
            Text("S", font_size=72, color=BLUE),
            Text("R", font_size=72, color=PURPLE),
        ).arrange(RIGHT, buff=1.5)

        words = VGroup(
            Text("Attack", font_size=28, color=GREEN),
            Text("Decay", font_size=28, color=TEAL),
            Text("Sustain", font_size=28, color=BLUE),
            Text("Release", font_size=28, color=PURPLE),
        )
        for word, letter in zip(words, letters):
            word.next_to(letter, DOWN, buff=0.3)

        with self.voiceover(
            text="A D S R stands for Attack, Decay, Sustain, and Release. "
                 "These four stages control how loud a sound is from start to finish."
        ) as tracker:
            for letter, word in zip(letters, words):
                self.play(FadeIn(letter, scale=1.5), FadeIn(word), run_time=0.5)
                self.wait(0.3)
            self.wait(tracker.duration - 3.2)

        # DEBUG: Update for envelope curve
        debug = update_debug_overlay(self, debug, "1. INTRO", "Envelope Curve")

        # Show envelope shape
        axes = Axes(
            x_range=[0, 4, 1], y_range=[0, 1.2, 0.5],
            x_length=10, y_length=3, tips=False,
        ).shift(DOWN * 0.5)

        # ADSR parameters
        attack, decay, sustain_level, sustain_end, release = 0.4, 0.5, 0.6, 2.5, 1.0

        def adsr(t):
            if t < attack: return t / attack
            if t < attack + decay: return 1 - (t - attack) / decay * (1 - sustain_level)
            if t < sustain_end: return sustain_level
            if t < sustain_end + release: return sustain_level * (1 - (t - sustain_end) / release)
            return 0

        envelope = axes.plot(adsr, x_range=[0, 4], color=RED, stroke_width=4)

        # Stage regions with colors
        attack_region = axes.get_area(envelope, x_range=[0, attack], color=GREEN, opacity=0.3)
        decay_region = axes.get_area(envelope, x_range=[attack, attack+decay], color=TEAL, opacity=0.3)
        sustain_region = axes.get_area(envelope, x_range=[attack+decay, sustain_end], color=BLUE, opacity=0.3)
        release_region = axes.get_area(envelope, x_range=[sustain_end, 4], color=PURPLE, opacity=0.3)

        self.play(
            FadeOut(letters), FadeOut(words),
            Create(axes), run_time=1
        )

        # DEBUG: Update for stage regions
        debug = update_debug_overlay(self, debug, "1. INTRO", "Stage Regions (A/D/S/R)")
        
        with self.voiceover(
            text="Here's what the envelope looks like. "
                 "Attack is how fast the sound reaches full volume. "
                 "Decay is the drop from peak to sustain level. "
                 "Sustain is the steady volume while you hold the note. "
                 "And Release is how long the sound fades after you let go."
        ) as tracker:
            self.play(Create(envelope), run_time=1)
            self.play(FadeIn(attack_region), run_time=0.5)
            self.wait(1.5)
            self.play(FadeIn(decay_region), run_time=0.5)
            self.wait(1.5)
            self.play(FadeIn(sustain_region), run_time=0.5)
            self.wait(1.5)
            self.play(FadeIn(release_region), run_time=0.5)
            self.wait(tracker.duration - 6)

        hide_debug_overlay(self, debug)
        self.play(*[FadeOut(m) for m in self.mobjects if m != title])
        self.wait(0.3)

    def math_section(self):
        """Show the mathematical relationship: Wave × Envelope = Result."""
        
        title = Text("ADSR: The Shape of Sound", font_size=29, color=YELLOW).to_edge(UP, buff=0.3)
        
        # DEBUG: Show section info
        debug = show_debug_overlay(self, "2. MATH", "Title")
        
        with self.voiceover(
            text="But how does this envelope actually shape the sound? "
                 "It's simple multiplication. "
                 "The envelope controls the wave's height at every moment."
        ) as tracker:
            section_title = Text("The Math Behind ADSR", font_size=36, color=WHITE)
            self.play(Write(section_title))
            self.wait(tracker.duration - 1)
            self.play(section_title.animate.scale(0.7).next_to(title, DOWN, buff=0.1))

        # DEBUG: Update for three rows
        debug = update_debug_overlay(self, debug, "2. MATH", "Three Rows Setup")

        # Three rows layout
        row_height = 1.6
        row1_y = 1.0
        row2_y = -0.5
        row3_y = -2.0

        # ADSR parameters
        total_time = 4.0
        attack, decay, sustain_level, sustain_end, release = 0.4, 0.5, 0.6, 2.5, 1.0

        def adsr(t):
            if t < 0: return 0
            if t < attack: return t / attack
            if t < attack + decay: return 1 - (t - attack) / decay * (1 - sustain_level)
            if t < sustain_end: return sustain_level
            if t < sustain_end + release: return sustain_level * (1 - (t - sustain_end) / release)
            return 0

        def make_axes(y_center, y_range_val=1.2):
            return Axes(
                x_range=[0, total_time, 1], y_range=[-y_range_val, y_range_val, 0.5],
                x_length=8, y_length=row_height, tips=False,
                axis_config={"stroke_width": 1, "stroke_color": GRAY},
            ).move_to(RIGHT * 0.5 + UP * y_center)

        axes1 = make_axes(row1_y)
        axes2 = make_axes(row2_y, y_range_val=1.1)
        axes3 = make_axes(row3_y)

        # Labels
        label1 = Text("Raw Wave", font_size=22, color=BLUE).move_to(LEFT * 5 + UP * row1_y)
        label2 = Text("× Envelope", font_size=22, color=RED).move_to(LEFT * 5 + UP * row2_y)
        label3 = Text("= Result", font_size=22, color=GREEN).move_to(LEFT * 5 + UP * row3_y)

        self.play(Create(axes1), Create(axes2), Create(axes3))
        self.play(Write(label1), Write(label2), Write(label3))

        # DEBUG: Update for raw wave
        debug = update_debug_overlay(self, debug, "2. MATH", "Row 1: Raw Wave")

        # Row 1: Raw wave
        freq = 8
        raw_wave = axes1.plot(
            lambda x: np.sin(freq * x * TAU / total_time),
            color=BLUE, stroke_width=2
        )

        with self.voiceover(
            text="First, we have a raw waveform with constant amplitude. "
                 "This is just a plain tone that goes on forever at the same volume."
        ) as tracker:
            self.play(Create(raw_wave), run_time=1.5)
            self.wait(tracker.duration - 1.5)

        # DEBUG: Update for envelope
        debug = update_debug_overlay(self, debug, "2. MATH", "Row 2: Envelope")

        # Row 2: Envelope
        env_curve = axes2.plot(adsr, x_range=[0, total_time], color=RED, stroke_width=3)
        env_fill = axes2.get_area(env_curve, x_range=[0, total_time], color=RED, opacity=0.3)

        with self.voiceover(
            text="Then we have the ADSR envelope. "
                 "Notice how it rises during attack, drops during decay, "
                 "holds steady during sustain, and fades during release."
        ) as tracker:
            self.play(Create(env_curve), FadeIn(env_fill), run_time=1.5)
            self.wait(tracker.duration - 1.5)

        # DEBUG: Update for result
        debug = update_debug_overlay(self, debug, "2. MATH", "Row 3: Result (Wave × Envelope)")

        # Row 3: Result with boundaries
        upper_bound = axes3.plot(adsr, x_range=[0, total_time], color=RED, stroke_width=2, stroke_opacity=0.5)
        lower_bound = axes3.plot(lambda x: -adsr(x), x_range=[0, total_time], color=RED, stroke_width=2, stroke_opacity=0.5)

        result_wave = axes3.plot(
            lambda x: adsr(x) * np.sin(freq * x * TAU / total_time),
            color=GREEN, stroke_width=3
        )

        with self.voiceover(
            text="When we multiply them together, the envelope becomes the boundary "
                 "that the wave fits inside. "
                 "The wave's height at any moment equals the envelope value times the raw wave."
        ) as tracker:
            self.play(Create(upper_bound), Create(lower_bound), run_time=1)
            self.play(Create(result_wave), run_time=2)
            self.wait(tracker.duration - 3)

        # DEBUG: Update for playhead animation
        debug = update_debug_overlay(self, debug, "2. MATH", "Playhead Animation")

        # Animate with playhead
        time_tracker = ValueTracker(0)

        playhead = always_redraw(lambda: VGroup(
            DashedLine(axes1.c2p(time_tracker.get_value(), -1.2), axes1.c2p(time_tracker.get_value(), 1.2), color=WHITE, stroke_width=2),
            DashedLine(axes2.c2p(time_tracker.get_value(), 0), axes2.c2p(time_tracker.get_value(), 1.1), color=WHITE, stroke_width=2),
            DashedLine(axes3.c2p(time_tracker.get_value(), -1.2), axes3.c2p(time_tracker.get_value(), 1.2), color=WHITE, stroke_width=2),
        ))

        self.add(playhead)

        with self.voiceover(
            text="Watch as the playhead moves through time. "
                 "During attack, the wave grows. During decay, it shrinks. "
                 "During sustain, it holds steady. And during release, it fades to silence."
        ) as tracker:
            self.play(time_tracker.animate.set_value(total_time), run_time=tracker.duration, rate_func=linear)

        hide_debug_overlay(self, debug)
        self.play(*[FadeOut(m) for m in self.mobjects if m != title])
        self.wait(0.3)

    def oscilloscope_section(self):
        """Show live oscilloscope with ADSR modulation."""
        
        title = Text("ADSR: The Shape of Sound", font_size=29, color=YELLOW).to_edge(UP, buff=0.3)
        self.add(title)
        
        # DEBUG: Show section info
        debug = show_debug_overlay(self, "3. OSCILLOSCOPE", "Title")

        with self.voiceover(
            text="Now let's see this on a real oscilloscope. "
                 "The waveform moves continuously, just like what your speaker does."
        ) as tracker:
            section_title = Text("Live Oscilloscope View", font_size=36, color=GREEN)
            self.play(Write(section_title))
            self.wait(1)
            self.play(FadeOut(section_title))

        # Create oscilloscope screen
        screen = Rectangle(
            width=12, height=4.5,
            stroke_color=GREEN, stroke_width=2,
            fill_color="#001100", fill_opacity=0.8,
        )

        # Grid lines
        grid = VGroup()
        for i in range(-5, 6):
            grid.add(Line(LEFT * 6 + UP * i * 0.4, RIGHT * 6 + UP * i * 0.4, stroke_width=0.5, stroke_color=GREEN_E))
        for i in range(-6, 7):
            grid.add(Line(DOWN * 2 + RIGHT * i, UP * 2 + RIGHT * i, stroke_width=0.5, stroke_color=GREEN_E))

        self.play(FadeIn(screen), FadeIn(grid))

        # Time and ADSR trackers
        time = ValueTracker(0)
        total_duration = 4.0
        attack, decay, sustain_level, sustain_end, release = 0.3, 0.4, 0.6, 2.5, 1.0

        def adsr(t):
            if t < 0: return 0
            if t < attack: return t / attack
            if t < attack + decay: return 1 - (t - attack) / decay * (1 - sustain_level)
            if t < sustain_end: return sustain_level
            if t < sustain_end + release: return sustain_level * (1 - (t - sustain_end) / release)
            return 0

        def get_modulated_wave(t):
            x_vals = np.linspace(-6, 6, 500)
            freq = 3
            base_amp = 1.8
            amp = adsr(t) * base_amp
            y_vals = amp * np.sin(freq * x_vals + t * freq * TAU)
            return [np.array([x, y, 0]) for x, y in zip(x_vals, y_vals)]

        wave = VMobject(stroke_color=GREEN, stroke_width=3)
        wave.set_points_smoothly(get_modulated_wave(0))

        # Envelope indicator on the side
        env_bar_bg = Rectangle(width=0.4, height=4, fill_color=GRAY, fill_opacity=0.3, stroke_width=1).shift(RIGHT * 6.5)
        env_bar = always_redraw(lambda: Rectangle(
            width=0.4, height=4 * adsr(time.get_value()),
            fill_color=GREEN, fill_opacity=0.8, stroke_width=0,
        ).align_to(env_bar_bg, DOWN).shift(RIGHT * 6.5))
        env_label = Text("Volume", font_size=18, color=GREEN).next_to(env_bar_bg, UP, buff=0.1)

        self.add(wave, env_bar_bg, env_bar, env_label)

        def update_wave(w):
            t = time.get_value()
            w.set_points_smoothly(get_modulated_wave(t))

        wave.add_updater(update_wave)

        # DEBUG: Update for live wave
        debug = update_debug_overlay(self, debug, "3. OSCILLOSCOPE", "Live Wave + Audio", "220Hz sine")

        with self.voiceover(
            text="Watch the wave's height change as the ADSR envelope progresses. "
                 "During attack, the wave grows from nothing to full size. "
                 "During decay, it shrinks to the sustain level. "
                 "Then it holds steady until release, when it fades away."
        ) as tracker:
            # Generate and add synced audio for this section
            audio_path = generate_adsr_tone(
                duration=tracker.duration,
                frequency=220.0,  # A3 - nice low tone
                attack=0.3 * (tracker.duration / total_duration),
                decay=0.4 * (tracker.duration / total_duration),
                sustain_level=0.6,
                release=1.0 * (tracker.duration / total_duration),
                waveform="sine",
            )
            self.add_sound(audio_path)
            self.play(time.animate.set_value(total_duration), run_time=tracker.duration, rate_func=linear)

        wave.clear_updaters()
        hide_debug_overlay(self, debug)
        self.play(*[FadeOut(m) for m in self.mobjects if m != title])
        self.wait(0.3)

    def comparison_section(self):
        """Side-by-side comparison of percussive vs pad."""
        
        title = Text("ADSR: The Shape of Sound", font_size=29, color=YELLOW).to_edge(UP, buff=0.3)
        self.add(title)
        
        # DEBUG: Show section info
        debug = show_debug_overlay(self, "4. COMPARISON", "Title")

        with self.voiceover(
            text="Different ADSR settings create completely different instruments. "
                 "Let's compare a percussive sound with a pad sound, "
                 "using the exact same waveform."
        ) as tracker:
            section_title = Text("Percussive vs Pad", font_size=36, color=ORANGE)
            self.play(Write(section_title))
            self.wait(tracker.duration - 1)
            self.play(section_title.animate.scale(0.7).next_to(title, DOWN, buff=0.1))

        # DEBUG: Update for side-by-side
        debug = update_debug_overlay(self, debug, "4. COMPARISON", "Side-by-side Setup")

        # Two side-by-side screens
        screen_left = Rectangle(width=5.5, height=3, stroke_color=ORANGE, stroke_width=2,
                                fill_color="#110500", fill_opacity=0.8).shift(LEFT * 3.5)
        screen_right = Rectangle(width=5.5, height=3, stroke_color=TEAL, stroke_width=2,
                                 fill_color="#001111", fill_opacity=0.8).shift(RIGHT * 3.5)

        label_left = Text("PERCUSSIVE", font_size=24, color=ORANGE).next_to(screen_left, UP, buff=0.1)
        label_right = Text("PAD", font_size=24, color=TEAL).next_to(screen_right, UP, buff=0.1)

        desc_left = Text("Fast attack\nShort decay\nNo sustain", font_size=16, color=ORANGE).next_to(screen_left, DOWN, buff=0.1)
        desc_right = Text("Slow attack\nLong sustain\nLong release", font_size=16, color=TEAL).next_to(screen_right, DOWN, buff=0.1)

        self.play(
            FadeIn(screen_left), FadeIn(screen_right),
            Write(label_left), Write(label_right),
            FadeIn(desc_left), FadeIn(desc_right),
        )

        # Time tracker
        time = ValueTracker(0)
        total_time = 4.0

        # Percussive: fast attack, short decay, no sustain
        def adsr_perc(t):
            attack, decay = 0.05, 0.3
            if t < attack: return t / attack
            if t < attack + decay: return 1 - (t - attack) / decay
            return 0

        # Pad: slow attack, long sustain, long release
        def adsr_pad(t):
            attack, decay, sustain_level, sustain_end, release = 0.8, 0.3, 0.7, 2.8, 1.2
            if t < attack: return t / attack
            if t < attack + decay: return 1 - (t - attack) / decay * (1 - sustain_level)
            if t < sustain_end: return sustain_level
            if t < sustain_end + release: return sustain_level * (1 - (t - sustain_end) / release)
            return 0

        def get_wave(t, adsr_func, x_offset):
            x_vals = np.linspace(-2.5, 2.5, 300)
            freq = 4
            amp = adsr_func(t) * 1.2
            y_vals = amp * np.sin(freq * x_vals + t * freq * TAU)
            return [np.array([x + x_offset, y, 0]) for x, y in zip(x_vals, y_vals)]

        wave_left = VMobject(stroke_color=ORANGE, stroke_width=3)
        wave_left.set_points_smoothly(get_wave(0, adsr_perc, -3.5))

        wave_right = VMobject(stroke_color=TEAL, stroke_width=3)
        wave_right.set_points_smoothly(get_wave(0, adsr_pad, 3.5))

        self.add(wave_left, wave_right)

        def update_left(w):
            w.set_points_smoothly(get_wave(time.get_value(), adsr_perc, -3.5))

        def update_right(w):
            w.set_points_smoothly(get_wave(time.get_value(), adsr_pad, 3.5))

        wave_left.add_updater(update_left)
        wave_right.add_updater(update_right)

        # DEBUG: Update for audio playback
        debug = update_debug_overlay(self, debug, "4. COMPARISON", "Live Animation + Audio", "330Hz perc+pad")

        with self.voiceover(
            text="The percussive sound hits hard and fades fast, like a drum or plucked string. "
                 "The pad sound swells slowly and sustains, like strings or a synth pad. "
                 "Same waveform, completely different character, just by changing ADSR."
        ) as tracker:
            # Generate both tones - they'll play simultaneously showing the contrast
            # Play percussive first (left channel feel)
            perc_audio = generate_adsr_tone(
                duration=total_time,
                frequency=330.0,  # E4
                attack=0.05,
                decay=0.3,
                sustain_level=0.0,
                release=0.1,
                waveform="sine",
            )
            # Play pad second (right channel feel) - offset slightly
            pad_audio = generate_adsr_tone(
                duration=total_time,
                frequency=330.0,  # Same note E4
                attack=0.8,
                decay=0.3,
                sustain_level=0.7,
                release=1.0,
                waveform="sine",
            )
            # Add both sounds - they'll play together showing contrast
            self.add_sound(perc_audio, gain=-6)  # Quieter so we can hear both
            self.add_sound(pad_audio, gain=-6)
            self.play(time.animate.set_value(total_time), run_time=tracker.duration, rate_func=linear)

        wave_left.clear_updaters()
        wave_right.clear_updaters()

        hide_debug_overlay(self, debug)
        self.play(*[FadeOut(m) for m in self.mobjects if m != title])
        self.wait(0.3)

    def conclusion_section(self):
        """Wrap up with key takeaways."""
        
        title = Text("ADSR: The Shape of Sound", font_size=29, color=YELLOW).to_edge(UP, buff=0.3)
        self.add(title)
        
        # DEBUG: Show section info
        debug = show_debug_overlay(self, "5. CONCLUSION", "Key Points")

        with self.voiceover(
            text="So remember: ADSR is just multiplication. "
                 "The envelope controls how loud the wave is at every moment. "
                 "Fast attack for punchy sounds. Slow attack for swells. "
                 "High sustain for organs. Low sustain for plucks. "
                 "Long release for reverb-like tails. Short release for tight sounds."
        ) as tracker:
            # Key points
            points = VGroup(
                Text("✓ ADSR = Amplitude × Time", font_size=28, color=GREEN),
                Text("✓ Attack: How fast sound starts", font_size=28, color=GREEN),
                Text("✓ Decay: Drop from peak", font_size=28, color=TEAL),
                Text("✓ Sustain: Volume while holding", font_size=28, color=BLUE),
                Text("✓ Release: Fade after letting go", font_size=28, color=PURPLE),
            ).arrange(DOWN, aligned_edge=LEFT, buff=0.4).shift(DOWN * 0.5)

            for point in points:
                self.play(FadeIn(point, shift=RIGHT * 0.5), run_time=0.5)
                self.wait(1.2)

        # DEBUG: Update for final message
        debug = update_debug_overlay(self, debug, "5. CONCLUSION", "Final Message")

        with self.voiceover(
            text="Now you understand the shape of sound. "
                 "In Strudel, you control ADSR with attack, decay, sustain, and release parameters. "
                 "Experiment and hear the difference!"
        ) as tracker:
            final = Text("Shape your sound with ADSR!", font_size=40, color=YELLOW)
            final.to_edge(DOWN, buff=0.5)
            self.play(Write(final))
            self.wait(tracker.duration - 1)

        hide_debug_overlay(self, debug)
        self.wait(1)
        self.play(*[FadeOut(m) for m in self.mobjects])
