"""
Lesson 01: Reference Pattern - Circular Cycle View
Visualizes "bd*4, ~ sn ~ sn, hh*8" as concentric circles showing the looping nature of cycles.
"""

from anim.animation_constants import ReferencePattern, Typography
from manim import (
    ORIGIN,
    TAU,
    WHITE,
    AnimationGroup,
    Create,
    FadeIn,
    FadeOut,
    Rotate,
    Text,
    VGroup,
    Write,
    linear,
)
from manim_voiceover import VoiceoverScene
from anim.pattern_utils import ReferencePatternVisualizer
from anim.reference_scene_utils import (
    animate_dots_by_layer,
    get_pattern_audio_path,
    group_dots_by_radius,
    hide_reference_debug_overlay,
    initialize_reference_scene,
    show_reference_debug_overlay,
)


class ReferenceCircular(VoiceoverScene):
    def construct(self):
        context = initialize_reference_scene(self)
        audio_full = get_pattern_audio_path(context.pattern_text)
        audio_short_candidate = get_pattern_audio_path(context.pattern_text, short=True)
        audio_reference = audio_short_candidate if audio_short_candidate.exists() else audio_full

        debug_overlay = show_reference_debug_overlay(
            self,
            scene_name="ReferenceCircular",
            pattern_text=context.pattern_text,
            audio_path=audio_reference,
        )

        self._show_intro()
        circles, dots = self._build_circular_layers(context)
        self._animate_playhead(dots, context.events)

        hide_reference_debug_overlay(self, debug_overlay)
        self.wait(0.5)

    def _show_intro(self):
        """Introduce the circular metaphor before visuals appear."""

        with self.voiceover(
            text="Now let's see the same pattern as a cycle - a continuous loop."
        ) as tracker:
            title = Text(
                "The Cycle View",
                font_size=Typography.SECTION,
                color=WHITE,
            )
            self.play(Write(title), run_time=1)
            self.wait(1)
            self.play(FadeOut(title))
            self.wait(tracker.duration - 2)

    def _build_circular_layers(self, context):
        """Create concentric circles and animate dot placement."""

        metadata = context.metadata
        instrument_list = self._comma_separated(metadata.instrument_names)
        radii = ReferencePattern.generate_circular_radii(metadata.layer_count)

        with self.voiceover(
            text=f"Each ring shows a layer: {instrument_list}."
        ) as tracker:
            circles, dots = ReferencePatternVisualizer.create_circular_view(
                context.pattern_text,
                radii=radii,
                metadata=context.metadata,
            )

            circles_only = VGroup(*[obj for obj in circles if obj != dots])
            self.play(Create(circles_only), run_time=2)
            self.wait(0.5)

            layer_groups = group_dots_by_radius(dots, radii)
            animate_dots_by_layer(self, layer_groups)

            remaining = max(0.1, tracker.duration - 5.5)
            self.wait(remaining)

        return circles, dots

    def _animate_playhead(self, dots, events):
        """Rotate the playhead and highlight dots across the cycle."""

        with self.voiceover(
            text="Watch the playhead sweep around. One rotation equals one cycle."
        ) as tracker:
            playhead = ReferencePatternVisualizer.create_circular_playhead(
                length=ReferencePattern.CIRCULAR_PLAYHEAD_LENGTH
            )
            self.play(FadeIn(playhead), run_time=0.3)

            rotation_run_time = 3.0
            highlight_anims = ReferencePatternVisualizer.build_dot_highlight_animations(
                dots,
                events,
                total_duration=rotation_run_time,
                scale_factor=ReferencePattern.CIRCULAR_DOT_HIGHLIGHT_SCALE,
            )

            self.play(
                AnimationGroup(
                    Rotate(
                        playhead,
                        TAU,
                        about_point=ORIGIN,
                        rate_func=linear,
                        run_time=rotation_run_time
                    ),
                    *highlight_anims,
                    lag_ratio=0
                )
            )

            remaining = max(0.1, tracker.duration - rotation_run_time)
            self.wait(remaining)

    @staticmethod
    def _comma_separated(items):
        if not items:
            return "nothing playing yet"
        readable = [item.capitalize() for item in items]
        if len(readable) == 1:
            return readable[0]
        return f"{', '.join(readable[:-1])}, and {readable[-1]}"
