"""
Lesson 01 Animation 4: Audio Effects Visualization
Shows how audio effects work: cutoff filter, distortion, reverb.
"""

from manim import (
    Axes,
    BLUE,
    Circle,
    Create,
    DOWN,
    DashedLine,
    Dot,
    FadeIn,
    Indicate,
    FadeOut,
    GRAY,
    GREEN,
    GrowFromCenter,
    LEFT,
    LaggedStart,
    ORANGE,
    PI,
    RED,
    RIGHT,
    Rectangle,
    Text,
    Transform,
    UP,
    VGroup,
    WHITE,
    Write,
    YELLOW,
    np,
)
from manim_voiceover import VoiceoverScene
from manim_utils import Colors, VoiceoverHelpers
import numpy as np
from functools import lru_cache

FX_CPS = 0.9
FX_CYCLES = 4
FX_TAIL = 0.6
FX_AUDIO_GAIN = 0.9
FX_AUDIO_MAX = 2.4


def build_stack_pattern(*, hh_effect="", snare_effect=""):
    hh_layer = f's(mini("hh*8")).gain(0.65){hh_effect}'
    snare_layer = f's(mini("~ sn ~ sn")).gain(0.85){snare_effect}'
    return f'stack(s(mini("bd*4")).gain(1.0), {snare_layer}, {hh_layer})'


EFFECT_PATTERNS = {
    "cutoff_bright": build_stack_pattern(),
    "cutoff_balanced": build_stack_pattern(hh_effect=".cutoff(4200)"),
    "cutoff_dark": build_stack_pattern(hh_effect=".cutoff(1200)"),
    "shape_clean": build_stack_pattern(),
    "shape_warm": build_stack_pattern(hh_effect=".shape(0.2)"),
    "shape_grit": build_stack_pattern(hh_effect=".shape(0.5)"),
    "shape_fuzz": build_stack_pattern(hh_effect=".shape(0.8)"),
    "reverb_dry": build_stack_pattern(),
    "reverb_room": build_stack_pattern(snare_effect=".room(0.4).size(0.5)"),
    "reverb_hall": build_stack_pattern(snare_effect=".room(0.9).size(0.9)"),
}


@lru_cache(maxsize=None)
def get_effect_audio_path(key: str):
    if key not in EFFECT_PATTERNS:
        raise KeyError(f"Unknown audio example key: {key}")
    return VoiceoverHelpers.resolve_pattern_audio(
        EFFECT_PATTERNS[key],
        cps=FX_CPS,
        cycles=FX_CYCLES,
        tail=FX_TAIL,
        pattern_mode="js",
    )


class AudioEffects(VoiceoverScene):
    def construct(self):
        # Set up voiceover service
        VoiceoverHelpers.setup_voiceover_service(self)

        # Title
        title = Text("Audio Effects Explained", font_size=42, color=BLUE)

        with self.voiceover(
            text="Audio effects transform your sounds, giving them color and character. Let's explore some common effects."
        ) as tracker:
            self.play(Write(title))
            self.wait(1)
            self.play(title.animate.to_edge(UP, buff=0.3))

        # Effect 1: Low-pass filter (cutoff)
        self.show_cutoff_filter()
        self.wait(1)
        self.clear_scene_except_title()

        # Effect 2: Distortion (shape)
        self.show_distortion()
        self.wait(1)
        self.clear_scene_except_title()

        # Effect 3: Reverb (room)
        self.show_reverb()
        self.wait(2)

    def show_cutoff_filter(self):
        subtitle = Text(
            "Low-Pass Filter: .cutoff()", font_size=32, color=ORANGE
        )
        subtitle.shift(UP * 2)
        self.play(Write(subtitle))

        explanation = Text(
            "Removes high frequencies (makes sound darker/muffled)",
            font_size=22,
            color=GRAY,
        ).next_to(subtitle, DOWN, buff=0.3)
        self.play(FadeIn(explanation))
        self.wait(1)

        self.play_before_after_demo(
            before_key="cutoff_bright",
            after_key="cutoff_balanced",
            before_caption="Before: No filter",
            after_caption="After: cutoff(4200)",
        )

        # Create frequency spectrum
        axes = Axes(
            x_range=[0, 20000, 5000],
            y_range=[0, 1.2, 0.5],
            x_length=8,
            y_length=3,
            axis_config={
                "color": WHITE,
                "include_tip": False,
                "include_numbers": False,
            },
        ).shift(DOWN * 0.8)

        x_label = Text("Frequency (Hz)", font_size=20, color=GRAY)
        x_label.next_to(axes.x_axis, DOWN, buff=0.3)
        y_label = Text("Level", font_size=20, color=GRAY)
        y_label.next_to(axes.y_axis, LEFT, buff=0.3)

        tick_labels = VGroup()
        for freq in [0, 5000, 10000, 15000, 20000]:
            label = Text(str(freq), font_size=16, color=GRAY)
            label.next_to(axes.c2p(freq, 0), DOWN, buff=0.15)
            tick_labels.add(label)

        self.play(Create(axes), Write(x_label), Write(y_label))
        self.play(*[FadeIn(label, shift=UP * 0.1) for label in tick_labels])

        # Original signal (full spectrum)
        original_signal = axes.plot(
            lambda x: 1.0 if x <= 20000 else 0,
            x_range=[0, 20000],
            color=GREEN,
            stroke_width=4,
        )
        original_label = Text("Original", font_size=20, color=GREEN)
        original_label.move_to(axes.c2p(18000, 1.1))

        self.play(Create(original_signal), Write(original_label))
        self.wait(1)

        # Filtered signal (cutoff at 4200 Hz)
        cutoff_freq = 4200
        filtered_signal = axes.plot(
            lambda x: (
                1.0 if x <= cutoff_freq else np.exp(-(x - cutoff_freq) / 2000)
            ),
            x_range=[0, 20000],
            color=RED,
            stroke_width=4,
        )

        cutoff_line = DashedLine(
            axes.c2p(cutoff_freq, 0),
            axes.c2p(cutoff_freq, 1.2),
            color=YELLOW,
            stroke_width=3,
        )
        cutoff_label = Text("cutoff(4200)", font_size=20, color=YELLOW)
        cutoff_label.next_to(cutoff_line, UP, buff=0.1)

        self.play(Create(cutoff_line), Write(cutoff_label))
        self.wait(0.5)
        self.play(
            Transform(original_signal, filtered_signal),
            original_label.animate.set_color(RED),
        )
        self.wait(1.5)

        # Show different cutoff values
        code_examples = VGroup(
            Text(".cutoff(8000)", font_size=20, color=BLUE, font="monospace"),
            Text("→ Bright", font_size=18, color=GRAY),
            Text(
                ".cutoff(4200)", font_size=20, color=ORANGE, font="monospace"
            ),
            Text("→ Balanced", font_size=18, color=GRAY),
            Text(".cutoff(1200)", font_size=20, color=RED, font="monospace"),
            Text("→ Dark/Muffled", font_size=18, color=GRAY),
        )

        for i in range(3):
            code_examples[i * 2].shift(DOWN * 2.5 + LEFT * 4 + DOWN * i * 0.6)
            code_examples[i * 2 + 1].next_to(
                code_examples[i * 2], RIGHT, buff=0.3
            )

        self.play(
            LaggedStart(*[Write(c) for c in code_examples], lag_ratio=0.3)
        )
        cutoff_pairs = [
            ("cutoff_bright", code_examples[0], code_examples[1]),
            ("cutoff_balanced", code_examples[2], code_examples[3]),
            ("cutoff_dark", code_examples[4], code_examples[5]),
        ]
        self.demo_audio_examples(cutoff_pairs)
        self.wait(1)

    def show_distortion(self):
        subtitle = Text("Distortion: .shape()", font_size=32, color=ORANGE)
        subtitle.shift(UP * 2)
        self.play(Write(subtitle))

        explanation = Text(
            "Adds grit and saturation (0 = clean, 1 = heavily distorted)",
            font_size=22,
            color=GRAY,
        ).next_to(subtitle, DOWN, buff=0.3)
        self.play(FadeIn(explanation))
        self.wait(1)

        self.play_before_after_demo(
            before_key="shape_clean",
            after_key="shape_grit",
            before_caption="Before: shape(0)",
            after_caption="After: shape(0.5)",
        )

        # Show waveform transformation
        axes = Axes(
            x_range=[0, 4, 1],
            y_range=[-1.5, 1.5, 0.5],
            x_length=8,
            y_length=4,
            axis_config={
                "color": WHITE,
                "include_tip": False,
                "include_numbers": False,
            },
        ).shift(DOWN * 0.5)

        self.play(Create(axes))

        # Clean sine wave
        clean_wave = axes.plot(
            lambda x: np.sin(2 * PI * x),
            x_range=[0, 4],
            color=GREEN,
            stroke_width=3,
        )
        clean_label = Text("Clean (shape = 0)", font_size=22, color=GREEN)
        clean_label.move_to(axes.c2p(2, 1.3))

        self.play(Create(clean_wave), Write(clean_label))
        self.wait(1)

        # Distorted wave (clipped)
        def distorted(x):
            original = np.sin(2 * PI * x)
            # Simulate soft clipping
            if original > 0.6:
                return 0.6 + 0.3 * np.tanh((original - 0.6) * 3)
            elif original < -0.6:
                return -0.6 + 0.3 * np.tanh((original + 0.6) * 3)
            return original

        distorted_wave = axes.plot(
            distorted, x_range=[0, 4], color=RED, stroke_width=3
        )
        distorted_label = Text(
            "Distorted (shape = 0.45)", font_size=22, color=RED
        )
        distorted_label.move_to(axes.c2p(2, 1.3))

        self.play(
            Transform(clean_wave, distorted_wave),
            Transform(clean_label, distorted_label),
        )
        self.wait(2)

        # Show examples with before/after audio
        distortion_specs = [
            (".shape(0)", "→ Clean / no distortion", BLUE),
            (".shape(0.2)", "→ Subtle warmth", BLUE),
            (".shape(0.5)", "→ Noticeable grit", ORANGE),
            (".shape(0.8)", "→ Heavy distortion", RED),
        ]
        example_mobjects = []
        for i, (code_text, desc_text, color) in enumerate(distortion_specs):
            code = Text(code_text, font_size=20, color=color, font="monospace")
            code.shift(DOWN * 3.2 + LEFT * 4 + DOWN * i * 0.5)
            desc = Text(desc_text, font_size=18, color=GRAY)
            desc.next_to(code, RIGHT, buff=0.3)
            example_mobjects.extend([code, desc])

        examples = VGroup(*example_mobjects)
        self.play(LaggedStart(*[Write(e) for e in examples], lag_ratio=0.3))
        distortion_pairs = [
            ("shape_clean", examples[0], examples[1]),
            ("shape_warm", examples[2], examples[3]),
            ("shape_grit", examples[4], examples[5]),
            ("shape_fuzz", examples[6], examples[7]),
        ]
        self.demo_audio_examples(distortion_pairs)
        self.wait(1)

    def show_reverb(self):
        subtitle = Text("Reverb: .room()", font_size=32, color=ORANGE)
        subtitle.shift(UP * 2.2)
        self.play(Write(subtitle))

        explanation = Text(
            "Adds space and reflections (0 = dry, 1 = huge hall)",
            font_size=22,
            color=GRAY,
        ).next_to(subtitle, DOWN, buff=0.3)
        self.play(FadeIn(explanation))
        self.wait(1)

        self.play_before_after_demo(
            before_key="reverb_dry",
            after_key="reverb_room",
            before_caption="Before: room(0)",
            after_caption="After: room(0.4)",
        )

        # Visualize sound in different room sizes
        # Small room
        small_room = Rectangle(width=3, height=2, color=BLUE, stroke_width=3)
        small_room.shift(LEFT * 4 + DOWN * 0.5)
        small_label = Text(
            "room(0.1)", font_size=20, color=BLUE, font="monospace"
        )
        small_label.next_to(small_room, DOWN, buff=0.3)
        small_desc = Text("Small Room", font_size=18, color=GRAY)
        small_desc.next_to(small_label, DOWN, buff=0.2)

        # Sound source in small room
        small_source = Dot(small_room.get_center(), radius=0.1, color=YELLOW)

        self.play(
            Create(small_room),
            Write(small_label),
            Write(small_desc),
            GrowFromCenter(small_source),
        )

        # Show sound waves emanating
        small_waves = VGroup()
        for i in range(3):
            wave = Circle(radius=0.3 + i * 0.4, color=YELLOW, stroke_width=2)
            wave.move_to(small_room.get_center())
            small_waves.add(wave)

        self.play(
            LaggedStart(*[Create(w) for w in small_waves], lag_ratio=0.3),
            run_time=1.5,
        )
        self.play(FadeOut(small_waves))
        self.wait(0.5)

        # Large hall
        large_room = Rectangle(width=5, height=3.5, color=RED, stroke_width=3)
        large_room.shift(RIGHT * 2.5 + DOWN * 0.3)
        large_label = Text(
            "room(0.9)", font_size=20, color=RED, font="monospace"
        )
        large_label.next_to(large_room, DOWN, buff=0.3)
        large_desc = Text("Large Hall", font_size=18, color=GRAY)
        large_desc.next_to(large_label, DOWN, buff=0.2)

        # Sound source in large room
        large_source = Dot(large_room.get_center(), radius=0.1, color=YELLOW)

        self.play(
            Create(large_room),
            Write(large_label),
            Write(large_desc),
            GrowFromCenter(large_source),
        )

        # Show more extensive waves
        large_waves = VGroup()
        for i in range(5):
            wave = Circle(radius=0.3 + i * 0.5, color=YELLOW, stroke_width=2)
            wave.move_to(large_room.get_center())
            large_waves.add(wave)

        self.play(
            LaggedStart(*[Create(w) for w in large_waves], lag_ratio=0.2),
            run_time=2.5,
        )
        self.wait(1)

        reverb_layout, reverb_refs = self.create_reverb_examples()
        flat_examples = [mob for row in reverb_layout for mob in row]
        self.play(
            LaggedStart(*[Write(m) for m in flat_examples], lag_ratio=0.2)
        )
        reverb_pairs = [
            ("reverb_dry", reverb_refs[0][0], reverb_refs[0][1]),
            ("reverb_room", reverb_refs[1][0], reverb_refs[1][1]),
            ("reverb_hall", reverb_refs[2][0], reverb_refs[2][1]),
        ]
        self.demo_audio_examples(reverb_pairs)
        self.wait(1)

    def clear_scene_except_title(self):
        """Clear everything except the title"""
        to_remove = [mob for mob in self.mobjects if mob.get_center()[1] < 2.5]
        self.play(*[FadeOut(mob) for mob in to_remove])

    def play_effect_audio(self, key, *, gain=FX_AUDIO_GAIN, max_duration=FX_AUDIO_MAX):
        audio_path = get_effect_audio_path(key)
        return VoiceoverHelpers.pattern_audio_asset(
            self,
            audio_path=audio_path,
            gain=gain,
            max_duration=max_duration,
            fade_out=0.2,
        )

    def demo_audio_examples(self, pairs):
        for key, code_text, desc_text in pairs:
            animations = [
                Indicate(code_text, color=Colors.HIGHLIGHT, scale_factor=1.05)
            ]
            if desc_text is not None:
                animations.append(
                    Indicate(desc_text, color=Colors.HIGHLIGHT, scale_factor=1.05)
                )
            self.play(*animations, run_time=0.6)
            with self.play_effect_audio(key) as audio:
                self.wait(audio.duration)
            self.wait(0.2)

    def play_before_after_demo(
        self,
        *,
        before_key: str,
        after_key: str,
        before_caption: str = "Before",
        after_caption: str = "After",
    ):
        before_text = Text(before_caption, font_size=24, color=GRAY)
        arrow = Text("→", font_size=24, color=GRAY)
        after_text = Text(after_caption, font_size=24, color=GRAY)
        comparison = VGroup(before_text, arrow, after_text).arrange(
            RIGHT, buff=0.3
        )
        comparison.to_edge(DOWN, buff=0.4)
        self.play(FadeIn(comparison, shift=UP * 0.2))

        self.play(
            Indicate(before_text, color=Colors.HIGHLIGHT, scale_factor=1.05),
            run_time=0.4,
        )
        with self.play_effect_audio(before_key) as before_audio:
            self.wait(before_audio.duration)
        self.wait(0.2)

        self.play(
            Indicate(after_text, color=Colors.HIGHLIGHT, scale_factor=1.05),
            run_time=0.4,
        )
        with self.play_effect_audio(after_key) as after_audio:
            self.wait(after_audio.duration)
        self.play(FadeOut(comparison))
        self.wait(0.2)

    def create_reverb_examples(self):
        specs = [
            (".room(0)", "→ Dry / no reflections", BLUE),
            (".room(0.4).size(0.5)", "→ Studio space", ORANGE),
            (".room(0.9).size(0.9)", "→ Huge hall", RED),
        ]
        rows = []
        pair_refs = []
        for code_text, desc_text, color in specs:
            code = Text(code_text, font_size=20, color=color, font="monospace")
            desc = Text(desc_text, font_size=18, color=GRAY)
            row = VGroup(code, desc).arrange(RIGHT, buff=0.3)
            rows.append(row)
            pair_refs.append((code, desc))
        layout = VGroup(*rows).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
        layout.to_edge(DOWN, buff=0.5)
        layout.shift(LEFT * 2)
        return layout, pair_refs
