"""
Lesson 01 Animation 3: Stack Layering
Visualizes how stack() combines multiple patterns into a full groove.
"""

from manim import (
    BLUE,
    BOLD,
    Create,
    DOWN,
    Dot,
    FadeIn,
    FadeOut,
    GRAY,
    GREEN,
    GrowFromCenter,
    LEFT,
    LaggedStart,
    Line,
    ORANGE,
    RED,
    RIGHT,
    Rectangle,
    Text,
    UP,
    VGroup,
    WHITE,
    Write,
    YELLOW,
    linear,
)
from manim_voiceover import VoiceoverScene
from manim_utils import Colors, AnimationHelpers, VoiceoverHelpers


class StackLayers(VoiceoverScene):
    def construct(self):
        # Set up voiceover service
        VoiceoverHelpers.setup_voiceover_service(self)

        # Title
        title = Text("Building Layers with stack()", font_size=42, color=BLUE)

        with self.voiceover(
            text="To create a full groove, we layer multiple patterns using the stack function."
        ):
            self.play(Write(title))
            self.wait(1)
            self.play(title.animate.to_edge(UP, buff=0.4))

        # Start with empty stage
        stage = Rectangle(width=11, height=5, color=WHITE, stroke_width=2)
        stage.shift(DOWN * 0.5)

        stage_label = Text("Sound Stage", font_size=28, color=GRAY)
        stage_label.next_to(stage, UP, buff=0.3)

        self.play(Create(stage), Write(stage_label))
        self.wait(1)

        # Layer 1: Kick drum
        layer1_code = AnimationHelpers.create_code_display(
            's("bd*4")', font_size=24, color=Colors.EVENT
        )
        layer1_code.move_to(stage.get_top() + DOWN * 0.8 + LEFT * 4)

        layer1_label = Text("Kick", font_size=20, color=Colors.EVENT)
        layer1_label.next_to(layer1_code, LEFT, buff=0.3)

        # Visual waveform for kick
        layer1_wave = self.create_kick_pattern()
        layer1_wave.next_to(layer1_code, RIGHT, buff=0.5)

        self.play(Write(layer1_label), Write(layer1_code))
        self.wait(0.5)
        self.play(Create(layer1_wave))
        self.wait(1)

        # Layer 2: Snare
        layer2_code = AnimationHelpers.create_code_display(
            's("~ sn ~ sn")', font_size=24, color=Colors.SUCCESS
        )
        layer2_code.move_to(stage.get_top() + DOWN * 2 + LEFT * 4)

        layer2_label = Text("Snare", font_size=20, color=Colors.SUCCESS)
        layer2_label.next_to(layer2_code, LEFT, buff=0.3)

        layer2_wave = self.create_snare_pattern()
        layer2_wave.next_to(layer2_code, RIGHT, buff=0.5)

        self.play(Write(layer2_label), Write(layer2_code))
        self.wait(0.5)
        self.play(Create(layer2_wave))
        self.wait(1)

        # Layer 3: Hi-hats
        layer3_code = AnimationHelpers.create_code_display(
            's("hh*8")', font_size=24, color=Colors.BEAT
        )
        layer3_code.move_to(stage.get_top() + DOWN * 3.2 + LEFT * 4)

        layer3_label = Text("Hi-hat", font_size=20, color=Colors.BEAT)
        layer3_label.next_to(layer3_code, LEFT, buff=0.3)

        layer3_wave = self.create_hihat_pattern()
        layer3_wave.next_to(layer3_code, RIGHT, buff=0.5)

        self.play(Write(layer3_label), Write(layer3_code))
        self.wait(0.5)
        self.play(Create(layer3_wave))
        self.wait(1.5)

        # Show stack() wrapping
        stack_code = VGroup(
            Text("stack(", font_size=28, color=BLUE, font="monospace"),
            layer1_code.copy().scale(0.8),
            Text(",", font_size=28, color=BLUE),
            layer2_code.copy().scale(0.8),
            Text(",", font_size=28, color=BLUE),
            layer3_code.copy().scale(0.8),
            Text(")", font_size=28, color=BLUE, font="monospace"),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.15)

        stack_code.to_edge(RIGHT, buff=1).shift(UP * 0.5)

        # Fade current view
        self.play(
            stage.animate.set_opacity(0.3),
            stage_label.animate.set_opacity(0.3),
            *[
                mob.animate.set_opacity(0.3)
                for mob in [
                    layer1_label,
                    layer1_code,
                    layer1_wave,
                    layer2_label,
                    layer2_code,
                    layer2_wave,
                    layer3_label,
                    layer3_code,
                    layer3_wave,
                ]
            ]
        )

        # Show stack syntax
        self.play(Write(stack_code), run_time=2)
        self.wait(2)

        # Fade out and show combined result
        self.play(
            FadeOut(stack_code),
            FadeOut(stage),
            FadeOut(stage_label),
            *[
                FadeOut(mob)
                for mob in [
                    layer1_label,
                    layer1_code,
                    layer1_wave,
                    layer2_label,
                    layer2_code,
                    layer2_wave,
                    layer3_label,
                    layer3_code,
                    layer3_wave,
                ]
            ]
        )

        # Combined groove visualization
        combined_title = Text(
            "The Complete Groove", font_size=38, color=ORANGE
        )
        combined_title.shift(UP * 2.5)
        self.play(Write(combined_title))

        # Timeline showing all three layers aligned
        timeline = Line(LEFT * 5.5, RIGHT * 5.5, color=WHITE, stroke_width=2)

        # Kick dots (red, 4 per cycle)
        kick_dots = VGroup()
        for i in range(4):
            x = -5.5 + (11 / 4) * (i + 0.5)
            dot = Dot(
                timeline.get_start() + RIGHT * (x + 5.5) + UP * 1.2,
                radius=0.15,
                color=RED,
            )
            kick_dots.add(dot)

        kick_label = Text("Kick", font_size=22, color=RED).next_to(
            kick_dots, LEFT, buff=0.8
        )

        # Snare dots (green, beats 2 and 4)
        snare_dots = VGroup()
        for i in [1, 3]:
            x = -5.5 + (11 / 4) * (i + 0.5)
            dot = Dot(
                timeline.get_start() + RIGHT * (x + 5.5),
                radius=0.15,
                color=GREEN,
            )
            snare_dots.add(dot)

        snare_label = Text("Snare", font_size=22, color=GREEN).next_to(
            snare_dots, LEFT, buff=0.8
        )

        # Hi-hat dots (yellow, 8 per cycle)
        hihat_dots = VGroup()
        for i in range(8):
            x = -5.5 + (11 / 8) * (i + 0.5)
            dot = Dot(
                timeline.get_start() + RIGHT * (x + 5.5) + DOWN * 1.2,
                radius=0.1,
                color=YELLOW,
            )
            hihat_dots.add(dot)

        hihat_label = Text("Hi-hat", font_size=22, color=YELLOW).next_to(
            hihat_dots, LEFT, buff=0.8
        )

        self.play(Create(timeline))
        self.play(
            FadeIn(kick_label),
            LaggedStart(
                *[GrowFromCenter(d) for d in kick_dots], lag_ratio=0.2
            ),
        )
        self.wait(0.5)
        self.play(
            FadeIn(snare_label),
            LaggedStart(
                *[GrowFromCenter(d) for d in snare_dots], lag_ratio=0.3
            ),
        )
        self.wait(0.5)
        self.play(
            FadeIn(hihat_label),
            LaggedStart(
                *[GrowFromCenter(d) for d in hihat_dots], lag_ratio=0.1
            ),
        )
        self.wait(2)

        # Animate playback with all layers
        playhead = Line(UP * 2, DOWN * 2, color=ORANGE, stroke_width=6)
        playhead.move_to(timeline.get_start() + UP * 0)
        self.play(Create(playhead))

        # Play through one cycle
        for i in range(8):
            x = -5.5 + (11 / 8) * (i + 0.5)
            target = timeline.get_start() + RIGHT * (x + 5.5)

            # Determine which sounds play
            animations = [playhead.animate.move_to(target)]

            # Hi-hat always
            animations.append(hihat_dots[i].animate.scale(2))

            # Kick on every other hi-hat
            if i % 2 == 0:
                kick_idx = i // 2
                animations.append(
                    kick_dots[kick_idx].animate.scale(2).set_color(ORANGE)
                )

            # Snare on beats 2 and 4 (indices 2 and 6)
            if i == 2:
                animations.append(
                    snare_dots[0].animate.scale(2).set_color(YELLOW)
                )
            elif i == 6:
                animations.append(
                    snare_dots[1].animate.scale(2).set_color(YELLOW)
                )

            self.play(*animations, rate_func=linear, run_time=0.35)

            # Reset scales
            reset_anims = [hihat_dots[i].animate.scale(0.5)]
            if i % 2 == 0:
                kick_idx = i // 2
                reset_anims.append(
                    kick_dots[kick_idx].animate.scale(0.5).set_color(RED)
                )
            if i == 2:
                reset_anims.append(
                    snare_dots[0].animate.scale(0.5).set_color(GREEN)
                )
            elif i == 6:
                reset_anims.append(
                    snare_dots[1].animate.scale(0.5).set_color(GREEN)
                )

            self.play(*reset_anims, run_time=0.15)

        self.wait(2)

    def create_kick_pattern(self):
        """Create a visual representation of kick pattern"""
        dots = VGroup()
        for i in range(4):
            dot = Dot(radius=0.1, color=RED)
            dot.shift(RIGHT * i * 0.5)
            dots.add(dot)
        return dots

    def create_snare_pattern(self):
        """Create a visual representation of snare pattern"""
        symbols = VGroup()
        for i, has_sound in enumerate([False, True, False, True]):
            if has_sound:
                dot = Dot(radius=0.1, color=GREEN)
            else:
                dot = Text("·", font_size=24, color=GRAY)
            dot.shift(RIGHT * i * 0.5)
            symbols.add(dot)
        return symbols

    def create_hihat_pattern(self):
        """Create a visual representation of hi-hat pattern"""
        dots = VGroup()
        for i in range(8):
            dot = Dot(radius=0.06, color=YELLOW)
            dot.shift(RIGHT * i * 0.3)
            dots.add(dot)
        return dots
