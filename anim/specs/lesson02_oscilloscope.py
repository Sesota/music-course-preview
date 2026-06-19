"""Real oscilloscope-style waveform animations.

These show ACTUAL moving waveforms like a real oscilloscope:
- Waveforms scroll/oscillate continuously
- ADSR visibly modulates the amplitude envelope
- Shows the connection: what you SEE is what you HEAR
"""

from manim import *
import numpy as np


class ADSRMultiplication(Scene):
    """THE KEY SCENE: Show exactly how ADSR envelope × waveform works.
    
    Shows three rows:
    1. Raw waveform (constant amplitude)
    2. ADSR envelope (the multiplier)
    3. Result = envelope shapes the wave boundaries
    
    The envelope becomes the BOUNDARY that the wave fits inside.
    """

    def construct(self):
        # Title
        title = Text("How ADSR Shapes Sound", font_size=44, color=YELLOW)
        title.to_edge(UP, buff=0.2)
        self.play(Write(title))

        # Layout: 3 rows showing the multiplication
        # Row 1: Raw wave (top)
        # Row 2: × ADSR envelope (middle)  
        # Row 3: = Result (bottom)

        row_height = 1.8
        row1_y = 1.5
        row2_y = -0.3
        row3_y = -2.1

        # Labels on the left
        label1 = Text("Raw Wave", font_size=24, color=BLUE).move_to(LEFT * 5.5 + UP * row1_y)
        label2 = Text("× Envelope", font_size=24, color=RED).move_to(LEFT * 5.5 + UP * row2_y)
        label3 = Text("= Result", font_size=24, color=GREEN).move_to(LEFT * 5.5 + UP * row3_y)

        self.play(Write(label1), Write(label2), Write(label3))

        # Time parameters
        total_time = 4.0
        attack = 0.4
        decay = 0.5
        sustain_level = 0.6
        sustain_end = 2.5
        release = 1.0

        def adsr(t):
            if t < 0: return 0
            if t < attack: return t / attack
            if t < attack + decay:
                return 1 - (t - attack) / decay * (1 - sustain_level)
            if t < sustain_end: return sustain_level
            if t < sustain_end + release:
                return sustain_level * (1 - (t - sustain_end) / release)
            return 0

        # Create axes for each row
        def make_axes(y_center, y_range_val=1.2):
            return Axes(
                x_range=[0, total_time, 1],
                y_range=[-y_range_val, y_range_val, 0.5],
                x_length=9,
                y_length=row_height,
                tips=False,
                axis_config={"stroke_width": 1, "stroke_color": GRAY},
            ).move_to(RIGHT * 0.5 + UP * y_center)

        axes1 = make_axes(row1_y)
        axes2 = make_axes(row2_y, y_range_val=1.1)
        axes3 = make_axes(row3_y)

        # Zero lines
        zero1 = axes1.plot(lambda x: 0, color=GRAY, stroke_width=1)
        zero3 = axes3.plot(lambda x: 0, color=GRAY, stroke_width=1)

        self.play(
            Create(axes1), Create(axes2), Create(axes3),
            Create(zero1), Create(zero3),
            run_time=1
        )

        # ROW 1: Raw waveform (constant amplitude sine wave)
        freq = 8  # cycles
        raw_wave = axes1.plot(
            lambda x: np.sin(freq * x * TAU / total_time),
            color=BLUE, stroke_width=2
        )
        raw_label = Text("Constant amplitude", font_size=18, color=BLUE_B)
        raw_label.next_to(axes1, UP, buff=0.05)

        self.play(Create(raw_wave), FadeIn(raw_label))
        self.wait(0.5)

        # ROW 2: ADSR envelope (positive only, shown as curve)
        env_curve = axes2.plot(adsr, x_range=[0, total_time], color=RED, stroke_width=3)
        
        # Fill under the curve to show it's a "shape"
        env_fill = axes2.get_area(env_curve, x_range=[0, total_time], color=RED, opacity=0.3)

        # ADSR stage labels
        a_pos = axes2.c2p(attack/2, -0.15)
        d_pos = axes2.c2p(attack + decay/2, -0.15)
        s_pos = axes2.c2p((attack + decay + sustain_end)/2, -0.15)
        r_pos = axes2.c2p(sustain_end + release/2, -0.15)

        stage_labels = VGroup(
            Text("A", font_size=20, color=RED).move_to(a_pos),
            Text("D", font_size=20, color=RED).move_to(d_pos),
            Text("S", font_size=20, color=RED).move_to(s_pos),
            Text("R", font_size=20, color=RED).move_to(r_pos),
        )

        self.play(Create(env_curve), FadeIn(env_fill))
        self.play(FadeIn(stage_labels))
        self.wait(0.5)

        # ROW 3: Result - but first show the envelope as BOUNDARIES
        # Upper boundary = +envelope, Lower boundary = -envelope
        upper_bound = axes3.plot(adsr, x_range=[0, total_time], color=RED, stroke_width=2, stroke_opacity=0.7)
        lower_bound = axes3.plot(lambda x: -adsr(x), x_range=[0, total_time], color=RED, stroke_width=2, stroke_opacity=0.7)

        bound_label = Text("Envelope = boundaries for the wave", font_size=18, color=RED_B)
        bound_label.next_to(axes3, DOWN, buff=0.05)

        self.play(
            Create(upper_bound), 
            Create(lower_bound),
            FadeIn(bound_label)
        )
        self.wait(1)

        # Now show the result wave INSIDE the boundaries
        result_wave = axes3.plot(
            lambda x: adsr(x) * np.sin(freq * x * TAU / total_time),
            color=GREEN, stroke_width=3
        )

        # Highlight insight
        insight = Text("Wave × Envelope = Wave fits inside envelope!", font_size=22, color=YELLOW)
        insight.to_edge(DOWN, buff=0.15)

        self.play(Create(result_wave), run_time=2)
        self.play(FadeIn(insight))
        self.wait(1)

        # Now animate it with a playhead sweeping across
        self.play(FadeOut(bound_label), FadeOut(raw_label))

        # Playhead line that shows current time
        time_tracker = ValueTracker(0)

        playhead1 = always_redraw(lambda: DashedLine(
            axes1.c2p(time_tracker.get_value(), -1.2),
            axes1.c2p(time_tracker.get_value(), 1.2),
            color=WHITE, stroke_width=2
        ))
        playhead2 = always_redraw(lambda: DashedLine(
            axes2.c2p(time_tracker.get_value(), 0),
            axes2.c2p(time_tracker.get_value(), 1.1),
            color=WHITE, stroke_width=2
        ))
        playhead3 = always_redraw(lambda: DashedLine(
            axes3.c2p(time_tracker.get_value(), -1.2),
            axes3.c2p(time_tracker.get_value(), 1.2),
            color=WHITE, stroke_width=2
        ))

        # Current amplitude indicators
        raw_dot = always_redraw(lambda: Dot(
            axes1.c2p(time_tracker.get_value(), np.sin(freq * time_tracker.get_value() * TAU / total_time)),
            color=BLUE, radius=0.1
        ))
        env_dot = always_redraw(lambda: Dot(
            axes2.c2p(time_tracker.get_value(), adsr(time_tracker.get_value())),
            color=RED, radius=0.1
        ))
        result_dot = always_redraw(lambda: Dot(
            axes3.c2p(time_tracker.get_value(), 
                     adsr(time_tracker.get_value()) * np.sin(freq * time_tracker.get_value() * TAU / total_time)),
            color=GREEN, radius=0.1
        ))

        self.add(playhead1, playhead2, playhead3, raw_dot, env_dot, result_dot)

        # Animate through the ADSR stages with explanations
        self.play(FadeOut(insight))

        # Attack phase
        attack_text = Text("ATTACK: Envelope rises → wave grows", font_size=20, color=GREEN)
        attack_text.to_edge(DOWN, buff=0.15)
        self.play(FadeIn(attack_text))
        self.play(time_tracker.animate.set_value(attack), run_time=1.5, rate_func=linear)

        # Decay phase
        self.play(FadeOut(attack_text))
        decay_text = Text("DECAY: Envelope drops → wave shrinks", font_size=20, color=TEAL)
        decay_text.to_edge(DOWN, buff=0.15)
        self.play(FadeIn(decay_text))
        self.play(time_tracker.animate.set_value(attack + decay), run_time=1.5, rate_func=linear)

        # Sustain phase
        self.play(FadeOut(decay_text))
        sustain_text = Text("SUSTAIN: Envelope steady → wave holds", font_size=20, color=BLUE)
        sustain_text.to_edge(DOWN, buff=0.15)
        self.play(FadeIn(sustain_text))
        self.play(time_tracker.animate.set_value(sustain_end), run_time=2, rate_func=linear)

        # Release phase
        self.play(FadeOut(sustain_text))
        release_text = Text("RELEASE: Envelope falls → wave fades", font_size=20, color=PURPLE)
        release_text.to_edge(DOWN, buff=0.15)
        self.play(FadeIn(release_text))
        self.play(time_tracker.animate.set_value(total_time), run_time=1.5, rate_func=linear)

        # Final insight
        self.play(FadeOut(release_text))
        final = Text("ADSR controls HOW LOUD the wave is at each moment!", font_size=24, color=YELLOW)
        final.to_edge(DOWN, buff=0.15)
        self.play(FadeIn(final))
        self.wait(2)

        self.play(*[FadeOut(m) for m in self.mobjects])


class LiveOscilloscope(Scene):
    """A real oscilloscope showing continuously moving waveforms."""

    def construct(self):
        # Title
        title = Text("What Sound Looks Like", font_size=44, color=BLUE)
        title.to_edge(UP, buff=0.3)
        self.play(Write(title))

        # Create oscilloscope "screen"
        screen = Rectangle(
            width=12, height=5,
            stroke_color=GREEN,
            stroke_width=2,
            fill_color="#001100",
            fill_opacity=0.8,
        ).shift(DOWN * 0.3)

        # Grid lines (like real oscilloscope)
        grid = VGroup()
        for i in range(-5, 6):
            h_line = Line(LEFT * 6 + UP * i * 0.4, RIGHT * 6 + UP * i * 0.4, stroke_width=0.5, stroke_color=GREEN_E)
            grid.add(h_line)
        for i in range(-6, 7):
            v_line = Line(DOWN * 2 + RIGHT * i, UP * 2 + RIGHT * i, stroke_width=0.5, stroke_color=GREEN_E)
            grid.add(v_line)
        grid.shift(DOWN * 0.3)

        self.play(FadeIn(screen), FadeIn(grid))

        # Time tracker for animation
        time = ValueTracker(0)
        frequency = ValueTracker(2)  # Hz (cycles per screen width)

        # The key: a wave that SCROLLS like real oscilloscope
        def get_scrolling_wave(t, freq, waveform="sine", amplitude=1.5):
            x_vals = np.linspace(-6, 6, 500)
            # Wave scrolls LEFT as time increases (like oscilloscope)
            phase = t * freq * TAU
            
            if waveform == "sine":
                y_vals = amplitude * np.sin(freq * x_vals + phase)
            elif waveform == "triangle":
                # Triangle wave
                y_vals = amplitude * (2 * np.abs(2 * ((freq * x_vals + phase) / TAU - np.floor((freq * x_vals + phase) / TAU + 0.5))) - 1)
            elif waveform == "sawtooth":
                y_vals = amplitude * (2 * ((freq * x_vals + phase) / TAU - np.floor(0.5 + (freq * x_vals + phase) / TAU)))
            elif waveform == "square":
                y_vals = amplitude * np.sign(np.sin(freq * x_vals + phase))
            
            points = [np.array([x, y, 0]) for x, y in zip(x_vals, y_vals)]
            return points

        # Create the moving wave
        wave = VMobject(stroke_color=GREEN, stroke_width=3)
        wave.set_points_smoothly(get_scrolling_wave(0, 2, "sine"))
        wave.shift(DOWN * 0.3)

        # Label showing what we're looking at
        wave_label = Text("SINE WAVE", font_size=28, color=GREEN)
        wave_label.next_to(screen, DOWN, buff=0.2)

        self.play(Create(wave), FadeIn(wave_label))

        # Animate the wave scrolling (like real oscilloscope)
        def update_wave(w):
            t = time.get_value()
            f = frequency.get_value()
            new_points = get_scrolling_wave(t, f, "sine")
            w.set_points_smoothly(new_points)
            w.shift(DOWN * 0.3)

        wave.add_updater(update_wave)

        # Let it run for a bit
        insight1 = Text("This is what a pure tone looks like - smooth and regular", font_size=24, color=WHITE)
        insight1.to_edge(DOWN, buff=0.3)
        self.play(FadeIn(insight1))
        self.play(time.animate.set_value(3), run_time=3, rate_func=linear)

        # Change frequency
        self.play(FadeOut(insight1))
        insight2 = Text("Higher frequency = higher pitch (more cycles)", font_size=24, color=WHITE)
        insight2.to_edge(DOWN, buff=0.3)
        self.play(FadeIn(insight2))

        self.play(
            frequency.animate.set_value(4),
            time.animate.set_value(6),
            run_time=3,
            rate_func=linear
        )

        # Back to normal
        self.play(
            frequency.animate.set_value(2),
            time.animate.set_value(8),
            run_time=2,
            rate_func=linear
        )

        wave.remove_updater(update_wave)
        self.play(FadeOut(insight2), FadeOut(wave_label))

        # Now show different waveforms
        waveforms = ["triangle", "sawtooth", "square"]
        labels = ["TRIANGLE - Softer harmonics", "SAWTOOTH - All harmonics (buzzy)", "SQUARE - Odd harmonics (hollow)"]
        colors = [TEAL, ORANGE, YELLOW]

        for wf, label, color in zip(waveforms, labels, colors):
            new_label = Text(label, font_size=24, color=color)
            new_label.next_to(screen, DOWN, buff=0.2)

            # Create new wave with different shape
            new_wave = VMobject(stroke_color=color, stroke_width=3)

            def make_updater(waveform):
                def updater(w):
                    t = time.get_value()
                    f = frequency.get_value()
                    new_points = get_scrolling_wave(t, f, waveform)
                    w.set_points_smoothly(new_points)
                    w.shift(DOWN * 0.3)
                return updater

            new_wave.set_points_smoothly(get_scrolling_wave(time.get_value(), 2, wf))
            new_wave.shift(DOWN * 0.3)

            self.play(
                Transform(wave, new_wave),
                FadeIn(new_label),
                wave.animate.set_stroke(color=color),
            )

            wave.add_updater(make_updater(wf))
            self.play(time.animate.set_value(time.get_value() + 3), run_time=3, rate_func=linear)
            wave.clear_updaters()

            self.play(FadeOut(new_label))

        # Final insight
        final = Text("Same pitch, different SHAPE = different TIMBRE (character)", font_size=24, color=WHITE)
        final.to_edge(DOWN, buff=0.3)
        self.play(FadeIn(final))
        self.wait(2)

        self.play(*[FadeOut(m) for m in self.mobjects])


class ADSROnWaveform(Scene):
    """Show ADSR as amplitude modulation on a live waveform.
    
    The KEY insight: ADSR is just multiplying the waveform by an envelope!
    """

    def construct(self):
        title = Text("ADSR: Shaping the Wave's Height", font_size=40, color=YELLOW)
        title.to_edge(UP, buff=0.3)
        self.play(Write(title))

        # Create oscilloscope screen
        screen = Rectangle(
            width=12, height=4,
            stroke_color=YELLOW,
            stroke_width=2,
            fill_color="#111100",
            fill_opacity=0.8,
        ).shift(UP * 0.5)

        self.play(FadeIn(screen))

        # Time tracker
        time = ValueTracker(0)

        # ADSR parameters (in seconds)
        total_duration = 4.0
        attack_time = 0.3
        decay_time = 0.4
        sustain_level = 0.6
        sustain_end = 2.5  # When key is "released"
        release_time = 1.0

        def adsr_envelope(t):
            """Returns amplitude multiplier at time t"""
            if t < 0:
                return 0
            elif t < attack_time:
                # Attack: 0 → 1
                return t / attack_time
            elif t < attack_time + decay_time:
                # Decay: 1 → sustain_level
                progress = (t - attack_time) / decay_time
                return 1 - progress * (1 - sustain_level)
            elif t < sustain_end:
                # Sustain: hold at sustain_level
                return sustain_level
            elif t < sustain_end + release_time:
                # Release: sustain_level → 0
                progress = (t - sustain_end) / release_time
                return sustain_level * (1 - progress)
            else:
                return 0

        # Create the modulated waveform
        def get_adsr_modulated_wave(t):
            x_vals = np.linspace(-6, 6, 500)
            freq = 3
            base_amp = 1.5

            # Get current ADSR amplitude
            amp = adsr_envelope(t) * base_amp

            # Sine wave with ADSR-modulated amplitude
            y_vals = amp * np.sin(freq * x_vals + t * freq * TAU)

            points = [np.array([x, y, 0]) for x, y in zip(x_vals, y_vals)]
            return points

        wave = VMobject(stroke_color=YELLOW, stroke_width=3)
        wave.set_points_smoothly(get_adsr_modulated_wave(0))
        wave.shift(UP * 0.5)

        # ADSR envelope curve at the bottom
        envelope_axes = Axes(
            x_range=[0, 4, 1],
            y_range=[0, 1.2, 0.5],
            x_length=10,
            y_length=2,
            tips=False,
        ).to_edge(DOWN, buff=0.5)

        envelope_curve = envelope_axes.plot(adsr_envelope, x_range=[0, 4], color=RED, stroke_width=3)
        
        # Labels for ADSR stages
        a_label = Text("A", font_size=24, color=RED).move_to(envelope_axes.c2p(0.15, -0.2))
        d_label = Text("D", font_size=24, color=RED).move_to(envelope_axes.c2p(0.5, -0.2))
        s_label = Text("S", font_size=24, color=RED).move_to(envelope_axes.c2p(1.5, -0.2))
        r_label = Text("R", font_size=24, color=RED).move_to(envelope_axes.c2p(3.0, -0.2))

        self.play(Create(envelope_axes), Create(envelope_curve))
        self.play(FadeIn(a_label), FadeIn(d_label), FadeIn(s_label), FadeIn(r_label))

        # Playhead on the envelope
        playhead = Dot(color=WHITE, radius=0.1)
        playhead.move_to(envelope_axes.c2p(0, 0))

        # Amplitude indicator line
        amp_line = always_redraw(
            lambda: DashedLine(
                envelope_axes.c2p(time.get_value(), 0),
                envelope_axes.c2p(time.get_value(), adsr_envelope(time.get_value())),
                color=WHITE,
                stroke_width=2,
            )
        )

        self.add(wave, amp_line)
        self.play(FadeIn(playhead))

        # Update functions
        def update_wave(w):
            t = time.get_value()
            new_points = get_adsr_modulated_wave(t)
            w.set_points_smoothly(new_points)
            w.shift(UP * 0.5)

        def update_playhead(p):
            t = time.get_value()
            p.move_to(envelope_axes.c2p(t, adsr_envelope(t)))

        wave.add_updater(update_wave)
        playhead.add_updater(update_playhead)

        # Insight text
        insight = Text("The RED envelope controls the wave's HEIGHT (volume)", font_size=24, color=WHITE)
        insight.move_to(DOWN * 0.5)
        self.play(FadeIn(insight))

        # Animate through ADSR
        # Attack
        attack_label = Text("ATTACK: Wave grows quickly", font_size=22, color=GREEN)
        attack_label.next_to(screen, UP, buff=0.1)
        self.play(FadeIn(attack_label))
        self.play(time.animate.set_value(attack_time), run_time=1, rate_func=linear)

        # Decay
        self.play(FadeOut(attack_label))
        decay_label = Text("DECAY: Drops to sustain level", font_size=22, color=TEAL)
        decay_label.next_to(screen, UP, buff=0.1)
        self.play(FadeIn(decay_label))
        self.play(time.animate.set_value(attack_time + decay_time), run_time=1, rate_func=linear)

        # Sustain
        self.play(FadeOut(decay_label))
        sustain_label = Text("SUSTAIN: Holds steady while key is pressed", font_size=22, color=BLUE)
        sustain_label.next_to(screen, UP, buff=0.1)
        self.play(FadeIn(sustain_label))
        self.play(time.animate.set_value(sustain_end), run_time=2, rate_func=linear)

        # Release
        self.play(FadeOut(sustain_label))
        release_label = Text("RELEASE: Fades out after key is released", font_size=22, color=PURPLE)
        release_label.next_to(screen, UP, buff=0.1)
        self.play(FadeIn(release_label))
        self.play(time.animate.set_value(total_duration), run_time=1.5, rate_func=linear)

        wave.remove_updater(update_wave)
        playhead.remove_updater(update_playhead)

        # Final insight
        self.play(FadeOut(release_label), FadeOut(insight))
        final = Text("ADSR = Amplitude envelope × Raw waveform", font_size=28, color=YELLOW)
        final.move_to(DOWN * 0.5)
        self.play(FadeIn(final))
        self.wait(2)

        self.play(*[FadeOut(m) for m in self.mobjects])


class PercussiveVsPadWaveform(Scene):
    """Side-by-side: see how ADSR makes the same wave sound different."""

    def construct(self):
        title = Text("Same Wave, Different Feel", font_size=40, color=WHITE)
        title.to_edge(UP, buff=0.3)
        self.play(Write(title))

        # Two oscilloscope screens side by side
        screen_left = Rectangle(
            width=5.5, height=3,
            stroke_color=ORANGE,
            stroke_width=2,
            fill_color="#110500",
            fill_opacity=0.8,
        ).shift(LEFT * 3.5 + UP * 0.5)

        screen_right = Rectangle(
            width=5.5, height=3,
            stroke_color=TEAL,
            stroke_width=2,
            fill_color="#001105",
            fill_opacity=0.8,
        ).shift(RIGHT * 3.5 + UP * 0.5)

        label_left = Text("PERCUSSIVE (Piano)", font_size=24, color=ORANGE)
        label_left.next_to(screen_left, UP, buff=0.1)

        label_right = Text("PAD (Strings)", font_size=24, color=TEAL)
        label_right.next_to(screen_right, UP, buff=0.1)

        self.play(
            FadeIn(screen_left), FadeIn(screen_right),
            FadeIn(label_left), FadeIn(label_right)
        )

        # Time tracker
        time = ValueTracker(0)
        total_time = 4.0

        # ADSR for percussive (fast attack, quick decay, low sustain)
        def adsr_percussive(t):
            attack, decay, sustain, release_start, release_time = 0.02, 0.3, 0.2, 2.0, 0.5
            if t < 0:
                return 0
            elif t < attack:
                return t / attack
            elif t < attack + decay:
                return 1 - (t - attack) / decay * (1 - sustain)
            elif t < release_start:
                return sustain
            elif t < release_start + release_time:
                return sustain * (1 - (t - release_start) / release_time)
            return 0

        # ADSR for pad (slow attack, high sustain, long release)
        def adsr_pad(t):
            attack, decay, sustain, release_start, release_time = 0.8, 0.2, 0.7, 2.5, 1.2
            if t < 0:
                return 0
            elif t < attack:
                return t / attack
            elif t < attack + decay:
                return 1 - (t - attack) / decay * (1 - sustain)
            elif t < release_start:
                return sustain
            elif t < release_start + release_time:
                return sustain * (1 - (t - release_start) / release_time)
            return 0

        # Wave generators
        def get_wave(t, adsr_func, x_offset, width=2.5):
            x_vals = np.linspace(-width, width, 250)
            freq = 4
            amp = adsr_func(t) * 1.2
            y_vals = amp * np.sin(freq * x_vals + t * freq * TAU)
            points = [np.array([x + x_offset, y + 0.5, 0]) for x, y in zip(x_vals, y_vals)]
            return points

        # Waves
        wave_left = VMobject(stroke_color=ORANGE, stroke_width=2)
        wave_left.set_points_smoothly(get_wave(0, adsr_percussive, -3.5))

        wave_right = VMobject(stroke_color=TEAL, stroke_width=2)
        wave_right.set_points_smoothly(get_wave(0, adsr_pad, 3.5))

        # Envelope displays
        env_axes_left = Axes(
            x_range=[0, 4, 1], y_range=[0, 1.1, 0.5],
            x_length=5, y_length=1.5, tips=False,
        ).shift(LEFT * 3.5 + DOWN * 2.2)

        env_axes_right = Axes(
            x_range=[0, 4, 1], y_range=[0, 1.1, 0.5],
            x_length=5, y_length=1.5, tips=False,
        ).shift(RIGHT * 3.5 + DOWN * 2.2)

        env_curve_left = env_axes_left.plot(adsr_percussive, x_range=[0, 4], color=ORANGE, stroke_width=2)
        env_curve_right = env_axes_right.plot(adsr_pad, x_range=[0, 4], color=TEAL, stroke_width=2)

        self.play(
            Create(env_axes_left), Create(env_axes_right),
            Create(env_curve_left), Create(env_curve_right),
        )

        # Playheads
        playhead_left = Dot(color=WHITE, radius=0.08)
        playhead_right = Dot(color=WHITE, radius=0.08)

        self.add(wave_left, wave_right)
        self.play(FadeIn(playhead_left), FadeIn(playhead_right))

        # Updaters
        def update_wave_left(w):
            t = time.get_value()
            w.set_points_smoothly(get_wave(t, adsr_percussive, -3.5))

        def update_wave_right(w):
            t = time.get_value()
            w.set_points_smoothly(get_wave(t, adsr_pad, 3.5))

        def update_ph_left(p):
            t = time.get_value()
            p.move_to(env_axes_left.c2p(t, adsr_percussive(t)))

        def update_ph_right(p):
            t = time.get_value()
            p.move_to(env_axes_right.c2p(t, adsr_pad(t)))

        wave_left.add_updater(update_wave_left)
        wave_right.add_updater(update_wave_right)
        playhead_left.add_updater(update_ph_left)
        playhead_right.add_updater(update_ph_right)

        # Insight
        insight = Text("Watch how the wave HEIGHT differs over time", font_size=24, color=WHITE)
        insight.to_edge(DOWN, buff=0.2)
        self.play(FadeIn(insight))

        # Animate
        self.play(time.animate.set_value(total_time), run_time=6, rate_func=linear)

        # Stop updaters
        wave_left.clear_updaters()
        wave_right.clear_updaters()
        playhead_left.clear_updaters()
        playhead_right.clear_updaters()

        # Final insights
        self.play(FadeOut(insight))
        
        insight_left = Text("Quick hit,\nfast fade", font_size=20, color=ORANGE)
        insight_left.next_to(screen_left, DOWN, buff=0.1)
        
        insight_right = Text("Slow swell,\nlong tail", font_size=20, color=TEAL)
        insight_right.next_to(screen_right, DOWN, buff=0.1)

        final = Text("SAME waveform + DIFFERENT envelope = DIFFERENT instrument!", font_size=24, color=YELLOW)
        final.to_edge(DOWN, buff=0.2)

        self.play(FadeIn(insight_left), FadeIn(insight_right), FadeIn(final))
        self.wait(3)

        self.play(*[FadeOut(m) for m in self.mobjects])


class FilterCutsFrequencies(Scene):
    """Show a filter cutting high frequencies from a complex wave."""

    def construct(self):
        title = Text("Filter: Removing Brightness", font_size=40, color=TEAL)
        title.to_edge(UP, buff=0.3)
        self.play(Write(title))

        # Oscilloscope screen
        screen = Rectangle(
            width=12, height=4.5,
            stroke_color=TEAL,
            stroke_width=2,
            fill_color="#001111",
            fill_opacity=0.8,
        )

        self.play(FadeIn(screen))

        time = ValueTracker(0)
        cutoff = ValueTracker(1.0)  # 1.0 = all frequencies, 0.0 = only fundamental

        def get_filtered_wave(t, cutoff_val):
            """Generate a wave with harmonics filtered by cutoff."""
            x_vals = np.linspace(-6, 6, 500)
            freq = 2

            # Start with fundamental
            y_vals = np.sin(freq * x_vals + t * freq * TAU)

            # Add harmonics that get filtered
            # 3rd harmonic
            if cutoff_val > 0.3:
                h3_amp = min(1.0, (cutoff_val - 0.3) / 0.3) * 0.33
                y_vals += h3_amp * np.sin(3 * freq * x_vals + t * 3 * freq * TAU)

            # 5th harmonic
            if cutoff_val > 0.5:
                h5_amp = min(1.0, (cutoff_val - 0.5) / 0.3) * 0.2
                y_vals += h5_amp * np.sin(5 * freq * x_vals + t * 5 * freq * TAU)

            # 7th harmonic
            if cutoff_val > 0.7:
                h7_amp = min(1.0, (cutoff_val - 0.7) / 0.3) * 0.14
                y_vals += h7_amp * np.sin(7 * freq * x_vals + t * 7 * freq * TAU)

            # Normalize
            y_vals = y_vals * 1.2 / (1 + 0.33 + 0.2 + 0.14)

            return [np.array([x, y, 0]) for x, y in zip(x_vals, y_vals)]

        wave = VMobject(stroke_color=TEAL, stroke_width=3)
        wave.set_points_smoothly(get_filtered_wave(0, 1.0))

        # Cutoff indicator
        cutoff_label = always_redraw(
            lambda: Text(
                f"Filter Cutoff: {int(cutoff.get_value() * 100)}%",
                font_size=28,
                color=YELLOW,
            ).to_edge(DOWN, buff=0.5)
        )

        # Brightness indicator bar
        brightness_bar_bg = Rectangle(
            width=8, height=0.4,
            stroke_color=WHITE, stroke_width=1,
            fill_opacity=0,
        ).shift(DOWN * 2.5)

        brightness_bar_fill = always_redraw(
            lambda: Rectangle(
                width=8 * cutoff.get_value(),
                height=0.4,
                fill_color=color_gradient([BLUE, TEAL, YELLOW, ORANGE], 4)[int(cutoff.get_value() * 3)],
                fill_opacity=0.8,
                stroke_width=0,
            ).align_to(brightness_bar_bg, LEFT).shift(DOWN * 2.5)
        )

        dark_label = Text("Dark", font_size=18, color=BLUE).next_to(brightness_bar_bg, LEFT)
        bright_label = Text("Bright", font_size=18, color=ORANGE).next_to(brightness_bar_bg, RIGHT)

        self.add(wave)
        self.play(
            FadeIn(cutoff_label),
            FadeIn(brightness_bar_bg),
            FadeIn(dark_label),
            FadeIn(bright_label),
        )
        self.add(brightness_bar_fill)

        # Updater for wave
        def update_wave(w):
            t = time.get_value()
            c = cutoff.get_value()
            w.set_points_smoothly(get_filtered_wave(t, c))

        wave.add_updater(update_wave)

        # Show full brightness first
        insight1 = Text("All harmonics present → Complex, bright wave shape", font_size=22, color=WHITE)
        insight1.next_to(screen, UP, buff=0.1)
        self.play(FadeIn(insight1))
        self.play(time.animate.set_value(3), run_time=3, rate_func=linear)

        # Sweep filter down
        self.play(FadeOut(insight1))
        insight2 = Text("Removing high frequencies → Rounder, darker shape", font_size=22, color=WHITE)
        insight2.next_to(screen, UP, buff=0.1)
        self.play(FadeIn(insight2))

        self.play(
            cutoff.animate.set_value(0.2),
            time.animate.set_value(8),
            run_time=5,
            rate_func=linear
        )

        # At low cutoff - almost pure sine
        self.play(FadeOut(insight2))
        insight3 = Text("Only fundamental left → Pure sine wave!", font_size=22, color=BLUE)
        insight3.next_to(screen, UP, buff=0.1)
        self.play(FadeIn(insight3))
        self.play(time.animate.set_value(11), run_time=3, rate_func=linear)

        # Sweep back up
        self.play(FadeOut(insight3))
        self.play(
            cutoff.animate.set_value(1.0),
            time.animate.set_value(14),
            run_time=3,
            rate_func=linear
        )

        wave.clear_updaters()

        # Final insight
        final = Text("Low-pass filter = removes high frequencies = darker sound", font_size=24, color=YELLOW)
        final.next_to(screen, UP, buff=0.1)
        self.play(FadeIn(final))
        self.wait(2)

        self.play(*[FadeOut(m) for m in self.mobjects])


if __name__ == "__main__":
    pass
