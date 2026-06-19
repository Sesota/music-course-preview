"""
Lesson 01: Reference Pattern - Linear Timeline View
Visualizes "bd*4, ~ sn ~ sn, hh*8" as a DAW-style linear timeline.
Shows three layers (kick/snare/hihat) with events distributed across one cycle.
"""

from anim.animation_constants import AudioLevels, ReferencePattern, Typography
from manim import (
    DOWN,
    LEFT,
    UP,
    WHITE,
    AnimationGroup,
    Create,
    FadeIn,
    FadeOut,
    Text,
    VGroup,
    Write,
    linear,
)
from anim.manim_utils import VoiceoverHelpers
from manim_voiceover import VoiceoverScene
from anim.pattern_utils import ReferencePatternVisualizer
from anim.reference_scene_utils import (
    animate_dots_by_layer,
    get_pattern_audio_path,
    group_dots_by_layer,
    hide_reference_debug_overlay,
    initialize_reference_scene,
    show_reference_debug_overlay,
)


class ReferenceLinear(VoiceoverScene):
    def construct(self):
        context = initialize_reference_scene(self)
        audio_full = get_pattern_audio_path(context.pattern_text)
        audio_short_candidate = get_pattern_audio_path(context.pattern_text, short=True)
        audio_short = audio_short_candidate if audio_short_candidate.exists() else audio_full

        debug_overlay = show_reference_debug_overlay(
            self,
            scene_name="ReferenceLinear",
            pattern_text=context.pattern_text,
            audio_path=audio_short,
        )

        self._show_intro(context.pattern_text)
        timeline, dots = self._build_timeline(context)
        self._populate_events(timeline, dots, context, audio_short)
        playhead = self._run_playhead_sweep(timeline, dots, context, audio_short)
        self._conclude_scene(timeline, playhead)

        hide_reference_debug_overlay(self, debug_overlay)
        self.wait(0.5)

    def _show_intro(self, pattern_text):
        """Display the title/subtitle sequence with narration."""

        with self.voiceover(
            text="Let's visualize our first complete drum pattern."
        ) as tracker:
            title = Text(
                "The Reference Pattern",
                font_size=Typography.SECTION,
                color=WHITE,
            )
            subtitle = Text(
                f'"{pattern_text}"',
                font="Monospace",
                font_size=Typography.SUBTITLE,
                color='#AAAAAA'
            )
            subtitle.next_to(title, DOWN, buff=0.3)

            self.play(Write(title), run_time=1)
            self.play(Write(subtitle), run_time=1)
            self.wait(tracker.duration - 2)

        self.play(FadeOut(title), FadeOut(subtitle))

    def _build_timeline(self, context):
        """Create and reveal the linear timeline structure."""

        timeline_width = ReferencePattern.TIMELINE_WIDTH
        timeline_height = ReferencePattern.TIMELINE_HEIGHT
        layer_count = context.metadata.layer_count
        layer_text = "layer" if layer_count == 1 else "layers"

        with self.voiceover(
            text=f"Here's a timeline divided into one cycle with {layer_count} {layer_text}."
        ) as tracker:
            timeline, dots = ReferencePatternVisualizer.create_linear_timeline(
                context.pattern_text,
                width=timeline_width,
                height=timeline_height,
                metadata=context.metadata,
            )

            timeline_structure = VGroup(*[obj for obj in timeline if obj != dots])
            self.play(Create(timeline_structure), run_time=2)
            self.wait(tracker.duration - 2)

        return timeline, dots

    def _populate_events(self, timeline, dots, context, audio_clip):
        """Animate labels and dots for each layer with narration and audio."""

        metadata = context.metadata
        timeline_height = ReferencePattern.TIMELINE_HEIGHT
        layer_summary = self._describe_layers(metadata)
        narration = f"{layer_summary} Listen for how each layer locks to the same cycle."

        with self.voiceover(text=narration) as tracker:
            labels = self._create_layer_labels(timeline, metadata)
            self.play(FadeIn(labels), run_time=0.5)

            VoiceoverHelpers.play_pattern_audio(
                self,
                audio_clip,
                gain=AudioLevels.REFERENCE_GAIN,
                start_after=ReferencePattern.AUDIO_START_DELAY,
            )

            layer_groups = group_dots_by_layer(
                dots,
                timeline_height,
                metadata.layer_count,
            )
            animate_dots_by_layer(self, layer_groups)

            self.wait(tracker.duration - 4.5)

    def _run_playhead_sweep(self, timeline, dots, context, audio_clip):
        """Play the highlight animation while sweeping the playhead."""

        timeline_width = ReferencePattern.TIMELINE_WIDTH
        timeline_height = ReferencePattern.TIMELINE_HEIGHT
        playhead = ReferencePatternVisualizer.create_playhead(
            width=timeline_width,
            height=timeline_height
        )
        layer_count = context.metadata.layer_count
        layer_text = "layer" if layer_count == 1 else "layers"

        with self.voiceover(
            text=f"Watch as all {layer_count} {layer_text} complete in the same amount of time."
        ):
            self.play(FadeIn(playhead), run_time=0.3)

        unique_time_positions = sorted({round(time_pos, 3) for _, time_pos, _ in context.events})
        playhead_runtime_estimate = (
            len(unique_time_positions) * ReferencePattern.PLAYHEAD_STEP_SECONDS
            + ReferencePattern.PLAYHEAD_RETURN_SECONDS
        )
        max_pattern_duration = playhead_runtime_estimate + ReferencePattern.PLAYHEAD_BUFFER

        with VoiceoverHelpers.pattern_audio_asset(
            self,
            audio_path=audio_clip,
            gain=AudioLevels.REFERENCE_GAIN,
            max_duration=max_pattern_duration,
            stop_after=playhead_runtime_estimate,
            fade_out=0.3,
        ) as tracker:
            playhead_runtime = tracker.duration
            highlight_anims = ReferencePatternVisualizer.build_dot_highlight_animations(
                dots,
                context.events,
                total_duration=playhead_runtime,
                scale_factor=ReferencePattern.LINEAR_DOT_HIGHLIGHT_SCALE,
            )

            target_x = timeline.get_right()[0]
            playhead_animation = playhead.animate(
                rate_func=linear,
                run_time=playhead_runtime
            ).move_to([target_x, playhead.get_center()[1], 0])

            self.play(
                AnimationGroup(
                    playhead_animation,
                    *highlight_anims,
                    lag_ratio=0
                )
            )

        return playhead

    def _conclude_scene(self, timeline, playhead):
        """Deliver the closing narration and subtle zoom."""

        with self.voiceover(
            text="This is how your code becomes rhythm."
        ) as tracker:
            self.play(
                FadeOut(playhead),
                timeline.animate.scale(1.1),
                run_time=1
            )
            self.wait(tracker.duration - 1)

    def _create_layer_labels(self, timeline, metadata):
        """Create labels for each layer (Kick, Snare, Hi-hat)"""
        labels = VGroup()

        label_texts = ReferencePattern.generate_timeline_labels(metadata)
        colors = ReferencePattern.generate_timeline_colors(metadata.layer_count)
        spacing = ReferencePattern.TIMELINE_HEIGHT / (metadata.layer_count + 1)
        positions = ReferencePattern.generate_timeline_positions(metadata.layer_count, spacing)

        for text, color, y_pos in zip(label_texts, colors, positions):
            label = Text(text, font_size=Typography.SMALL_LABEL, color=color)
            label.move_to(LEFT * ReferencePattern.TIMELINE_LABEL_X_OFFSET + UP * y_pos)
            labels.add(label)

        return labels

    def _describe_layers(self, metadata):
        """Generate a friendly narration string describing each layer."""

        descriptors = []
        for name, count in zip(metadata.instrument_names, metadata.events_per_layer):
            if count == 0:
                continue
            readable = name.capitalize()
            needs_plural = not readable.endswith('s') and count != 1
            label = f"{readable}s" if needs_plural else readable
            descriptors.append(f"{count} {label}")

        if not descriptors:
            return "This cycle is silent."

        if len(descriptors) == 1:
            return f"{descriptors[0]} stretch across the whole cycle."

        return f"{', '.join(descriptors[:-1])}, and {descriptors[-1]} layer the groove."
