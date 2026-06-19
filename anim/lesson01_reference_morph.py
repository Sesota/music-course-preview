"""
Lesson 01: Reference Pattern - Linear to Circular Morph
The "Aha Moment" - shows that timeline and cycle are the same thing!
"""

from manim import *
from manim_voiceover import VoiceoverScene
from anim.manim_utils import VoiceoverHelpers
from anim.pattern_utils import ReferencePatternVisualizer, PatternParser, extract_pattern_metadata
from anim.animation_constants import AudioLevels, MorphView, ReferencePattern, Typography
from anim.reference_scene_utils import (
    get_pattern_audio_path,
    hide_reference_debug_overlay,
    show_reference_debug_overlay,
)
from anim.video_dsl.reference_pattern_utils import (
    resolve_radii,
    wrap_timeline_into_circle,
)


class LinearToCircularMorph(VoiceoverScene):
    def construct(self):
        # Setup voiceover
        VoiceoverHelpers.setup_voiceover_service(self)

        pattern_text = ReferencePattern.MINI_NOTATION
        metadata = extract_pattern_metadata(pattern_text)
        timeline_width = MorphView.TIMELINE_WIDTH
        timeline_height = MorphView.TIMELINE_HEIGHT
        radii_main = resolve_radii(MorphView.CIRCULAR_RADII, metadata.layer_count)
        connection_angle = PI / 2
        events = PatternParser.parse_mini_notation(pattern_text)
        audio_full = get_pattern_audio_path(pattern_text)
        audio_short_candidate = get_pattern_audio_path(pattern_text, short=True)
        audio_short = audio_short_candidate if audio_short_candidate.exists() else audio_full

        debug_overlay = show_reference_debug_overlay(
            self,
            scene_name="ReferenceMorph",
            pattern_text=pattern_text,
            audio_path=audio_short,
        )

        timeline, timeline_dots = ReferencePatternVisualizer.create_linear_timeline(
            pattern_text,
            width=timeline_width,
            height=timeline_height,
            metadata=metadata,
        )
        timeline.remove(timeline_dots)

        # [0-5s] Start with Linear
        with self.voiceover(
            text="These two views might look different, but they're showing the exact same thing."
        ) as tracker:
            self.play(
                FadeIn(timeline),
                FadeIn(timeline_dots),
                run_time=1.5
            )
            self.wait(max(0.1, tracker.duration - 1.5))

        # [5-15s] The Transformation
        with self.voiceover(
            text="Watch what happens when the timeline wraps around."
        ) as tracker:
            circle_outline_active, circle_dots_active = wrap_timeline_into_circle(
                self,
                pattern_text=pattern_text,
                timeline_width=timeline_width,
                timeline_height=timeline_height,
                timeline=timeline,
                timeline_dots=timeline_dots,
                radii=radii_main,
                mirror_lines=False,
                events=events,
                layer_count=metadata.layer_count,
            )

            circles = VGroup(circle_outline_active, circle_dots_active)
            connection_angle = PI / 2

            remaining = max(0.1, tracker.duration - 3.7)
            self.wait(remaining)

        # [15-22s] Complete the Circle + Show Connection (pattern audio only)
        audio_source = audio_short

        rotation_run_time = MorphView.ROTATION_SECONDS
        with VoiceoverHelpers.pattern_audio_asset(
            self,
            audio_path=audio_source,
            gain=AudioLevels.REFERENCE_MORPH_GAIN,
            stop_after=rotation_run_time,
            fade_out=0.25,
        ) as tracker:
            playhead = ReferencePatternVisualizer.create_circular_playhead(
                length=MorphView.PLAYHEAD_LENGTH,
                start_angle=connection_angle
            )
            self.play(FadeIn(playhead), run_time=0.3)

            rotation_run_time = tracker.duration
            highlight_duration = min(0.25, max(0.1, rotation_run_time / 8))
            highlight_anims = ReferencePatternVisualizer.build_dot_highlight_animations(
                circle_dots_active,
                events,
                total_duration=rotation_run_time,
                highlight_duration=highlight_duration,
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

            remaining = max(0.0, tracker.duration - rotation_run_time)
            if remaining > 0:
                self.wait(remaining)

        # [22-30s] Side-by-Side Comparison
        with self.voiceover(
            text="Same pattern, same timing, just different ways of seeing the loop."
        ) as tracker:
            if circles is not None:
                self.play(FadeOut(circles), FadeOut(playhead))

            timeline_left, dots_left = ReferencePatternVisualizer.create_linear_timeline(
                pattern_text,
                width=MorphView.SIDE_BY_SIDE_LINEAR_WIDTH,
                height=MorphView.SIDE_BY_SIDE_LINEAR_HEIGHT,
                metadata=metadata,
            )
            timeline_left.shift(
                LEFT * MorphView.SIDE_BY_SIDE_LINEAR_SHIFT
                + UP * MorphView.SIDE_BY_SIDE_LINEAR_OFFSET
            )

            linear_label = Text("Linear", font_size=Typography.LABEL, color=WHITE)
            linear_label.next_to(timeline_left, UP, buff=0.3)

            side_radii = resolve_radii(MorphView.SIDE_BY_SIDE_CIRCULAR_RADII, metadata.layer_count)
            circles_right, dots_right = ReferencePatternVisualizer.create_circular_view(
                pattern_text,
                radii=side_radii,
                metadata=metadata,
            )
            circles_right.rotate(connection_angle - PI / 2, about_point=ORIGIN)
            circles_right.shift(RIGHT * MorphView.SIDE_BY_SIDE_HORIZONTAL_SHIFT)

            circular_label = Text("Circular", font_size=Typography.LABEL, color=WHITE)
            circular_label.move_to(
                RIGHT * MorphView.SIDE_BY_SIDE_HORIZONTAL_SHIFT
                + UP * MorphView.SIDE_BY_SIDE_CIRCULAR_LABEL_Y
            )

            self.play(
                FadeIn(timeline_left),
                FadeIn(linear_label),
                FadeIn(circles_right),
                FadeIn(circular_label),
                run_time=1.5
            )

            playhead_left = ReferencePatternVisualizer.create_playhead(
                width=MorphView.SIDE_BY_SIDE_LINEAR_WIDTH,
                height=MorphView.SIDE_BY_SIDE_LINEAR_HEIGHT,
            )
            playhead_left.move_to(timeline_left.get_left())

            playhead_right = ReferencePatternVisualizer.create_circular_playhead(
                length=MorphView.SIDE_BY_SIDE_PLAYHEAD_LENGTH,
                start_angle=connection_angle
            )
            playhead_right.shift(RIGHT * MorphView.SIDE_BY_SIDE_HORIZONTAL_SHIFT)

            self.play(
                FadeIn(playhead_left),
                FadeIn(playhead_right),
                run_time=0.3
            )

            side_rotation_run_time = MorphView.SIDE_BY_SIDE_DURATION
            highlight_duration = MorphView.HIGHLIGHT_DURATION

            linear_highlights = ReferencePatternVisualizer.build_dot_highlight_animations(
                dots_left,
                events,
                total_duration=side_rotation_run_time,
                highlight_duration=highlight_duration,
                scale_factor=MorphView.LINEAR_HIGHLIGHT_SCALE,
            )

            circular_highlights = ReferencePatternVisualizer.build_dot_highlight_animations(
                dots_right,
                events,
                total_duration=side_rotation_run_time,
                highlight_duration=highlight_duration,
                scale_factor=MorphView.CIRCULAR_HIGHLIGHT_SCALE,
            )

            self.play(
                playhead_left.animate(rate_func=linear).move_to(timeline_left.get_right()),
                Rotate(
                    playhead_right,
                    TAU,
                    about_point=RIGHT * MorphView.SIDE_BY_SIDE_HORIZONTAL_SHIFT,
                    rate_func=linear
                ),
                *linear_highlights,
                *circular_highlights,
                run_time=side_rotation_run_time
            )

            remaining = max(0.1, tracker.duration - 4.3)
            self.wait(remaining)

        hide_reference_debug_overlay(self, debug_overlay)
        self.wait(0.5)
