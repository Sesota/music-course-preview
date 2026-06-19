"""
Appendix Animation: The Spiral of Fifths
Visualizes the circle of fifths as a 3D helix that fails to close,
revealing the Pythagorean Comma — the mathematical reason equal
temperament is a compromise.
Key concepts: circle of fifths, Pythagorean comma, equal temperament
Duration: ~75 seconds
"""

from manim import *
import numpy as np

from anim.tuning_helpers import (
    PURE_COLOR,
    ET_COLOR,
    NOTE_COLOR,
    COMMA_COLOR,
    MISMATCH_COLOR,
    FIFTHS_ORDER,
    TuningMath,
    SpiralGeometry,
)
from reference_scene_utils import (
    show_debug_overlay,
    update_debug_overlay,
    hide_debug_overlay,
)

# Spiral parameters
SPIRAL_RADIUS = 2.5
HEIGHT_PER_STEP = 0.18
NUM_STEPS = 12


class SpiralOfFifths(ThreeDScene):
    """
    3D visualization of the circle of fifths failing to close.

    Section 1 (0-12s):  Title + introduce the 2D circle of 12 notes
    Section 2 (12-35s): Build the spiral note-by-note, stacking fifths
    Section 3 (35-50s): Camera rotation reveals the 3D gap
    Section 4 (50-62s): Zoom on gap + label Pythagorean Comma with math
    Section 5 (62-75s): Compress spiral → flat circle (equal temperament fix)

    Expected duration: ~75 seconds
    """

    def construct(self):
        # ── Section 1: Title + 2D Circle ──────────────────────
        # Start with a top-down view (looking at the XY plane)
        self.set_camera_orientation(phi=0 * DEGREES, theta=-90 * DEGREES)

        debug = show_debug_overlay(self, "1. CIRCLE", "Title")

        title = Text(
            "The Circle of Fifths", font_size=44, color=BLUE,
        )
        title.to_edge(UP, buff=0.4)
        # Fix title to camera so it stays readable during 3D rotation
        self.add_fixed_in_frame_mobjects(title)

        self.play(Write(title), run_time=1)

        # Draw a faint circle as the "expected" closed path
        guide_circle = Circle(
            radius=SPIRAL_RADIUS, color=GRAY, stroke_width=1.5, stroke_opacity=0.4,
        )
        self.play(Create(guide_circle), run_time=1)

        # Place 12 note labels around the circle at equal spacing
        note_labels_2d = VGroup()
        for i in range(12):
            angle = i * (7 / 12) * 2 * np.pi - np.pi / 2
            pos = (SPIRAL_RADIUS + 0.45) * np.array([np.cos(angle), np.sin(angle), 0])
            label = Text(FIFTHS_ORDER[i], font_size=20, color=NOTE_COLOR)
            label.move_to(pos)
            note_labels_2d.add(label)

        self.play(LaggedStart(*[FadeIn(l) for l in note_labels_2d], lag_ratio=0.08), run_time=2)
        self.wait(1.5)

        subtitle = Text(
            "If we stack 12 perfect fifths, do we get back to where we started?",
            font_size=22, color=GRAY_B,
        )
        subtitle.to_edge(DOWN, buff=0.4)
        self.add_fixed_in_frame_mobjects(subtitle)
        self.play(FadeIn(subtitle, shift=UP * 0.2), run_time=0.8)
        self.wait(2)
        self.play(FadeOut(subtitle))
        self.remove_fixed_in_frame_mobjects(subtitle)

        # Remove 2D labels and guide before building spiral
        self.play(FadeOut(note_labels_2d), FadeOut(guide_circle), run_time=0.8)

        # ── Section 2: Build the Spiral ───────────────────────
        debug = update_debug_overlay(self, debug, "2. SPIRAL", "Building")

        # Compute spiral points
        spiral_pts = SpiralGeometry.spiral_points(
            radius=SPIRAL_RADIUS,
            height_per_step=HEIGHT_PER_STEP,
            num_steps=NUM_STEPS,
        )

        # Convert to 3D Manim points
        dots = VGroup()
        labels_3d = VGroup()
        segments = VGroup()

        for i, pt in enumerate(spiral_pts):
            dot = Dot3D(point=pt, radius=0.08, color=NOTE_COLOR)
            dots.add(dot)

            if i <= 12:
                name = FIFTHS_ORDER[i % 12]
                suffix = "'" if i == 12 else ""
                label = Text(
                    f"{name}{suffix}", font_size=18, color=NOTE_COLOR,
                )
                label_pos = pt + 0.4 * np.array([
                    np.cos(i * (7 / 12) * 2 * np.pi - np.pi / 2),
                    np.sin(i * (7 / 12) * 2 * np.pi - np.pi / 2),
                    0,
                ])
                label.move_to(label_pos)
                labels_3d.add(label)

            if i > 0:
                seg = Line(
                    start=spiral_pts[i - 1], end=pt,
                    color=PURE_COLOR, stroke_width=3,
                )
                segments.add(seg)

        # Animate building the spiral — batch to reduce animation count
        self.play(FadeIn(dots[0]), FadeIn(labels_3d[0]), run_time=0.5)

        # First 6 notes individually for narrative pacing
        for i in range(1, 7):
            anims = [Create(segments[i - 1]), FadeIn(dots[i])]
            if i < len(labels_3d):
                anims.append(FadeIn(labels_3d[i]))
            self.play(*anims, run_time=0.5)

        # Remaining notes (7-12) in batches of 2 for speed
        for i in range(7, len(spiral_pts), 2):
            anims = [Create(segments[i - 1]), FadeIn(dots[i])]
            if i < len(labels_3d):
                anims.append(FadeIn(labels_3d[i]))
            if i + 1 < len(spiral_pts):
                anims.extend([Create(segments[i]), FadeIn(dots[i + 1])])
                if i + 1 < len(labels_3d):
                    anims.append(FadeIn(labels_3d[i + 1]))
            self.play(*anims, run_time=0.6)

        self.wait(1)

        # ── Section 3: Camera Reveal ──────────────────────────
        debug = update_debug_overlay(self, debug, "3. REVEAL", "Camera rotation")

        self.play(FadeOut(title), run_time=0.5)
        self.remove_fixed_in_frame_mobjects(title)

        reveal_text = Text(
            "But look from the side...", font_size=28, color=YELLOW,
        )
        reveal_text.to_edge(UP, buff=0.4)
        self.add_fixed_in_frame_mobjects(reveal_text)
        self.play(FadeIn(reveal_text), run_time=0.5)

        # Rotate camera to reveal the 3D structure
        self.move_camera(
            phi=65 * DEGREES,
            theta=-60 * DEGREES,
            run_time=4,
            rate_func=smooth,
        )
        self.wait(1)

        # Slow orbit to let the viewer absorb the spiral
        self.move_camera(
            theta=-120 * DEGREES,
            run_time=4,
            rate_func=smooth,
        )
        self.wait(1)

        self.play(FadeOut(reveal_text), run_time=0.5)
        self.remove_fixed_in_frame_mobjects(reveal_text)

        # ── Section 4: The Gap (Pythagorean Comma) ────────────
        debug = update_debug_overlay(
            self, debug, "4. COMMA", "Pythagorean gap",
        )

        # Draw attention to the gap between start and end
        start_pt = spiral_pts[0]
        end_pt = spiral_pts[-1]

        # Vertical line showing the gap
        gap_line = Line(
            start=np.array([start_pt[0], start_pt[1], start_pt[2]]),
            end=np.array([end_pt[0], end_pt[1], end_pt[2]]),
            color=COMMA_COLOR, stroke_width=5,
        )

        # Re-orient camera to see the gap clearly
        self.move_camera(
            phi=45 * DEGREES,
            theta=-90 * DEGREES,
            run_time=2,
        )

        self.play(Create(gap_line), run_time=1)

        # Labels (fixed in frame for readability)
        gap_label = Text(
            "Pythagorean Comma", font_size=32, color=COMMA_COLOR,
        )
        gap_label.to_edge(UP, buff=0.4)
        self.add_fixed_in_frame_mobjects(gap_label)
        self.play(Write(gap_label), run_time=0.8)

        math_line1 = MathTex(
            r"\left(\frac{3}{2}\right)^{12} \approx 129.746",
            font_size=30, color=PURE_COLOR,
        )
        math_line2 = MathTex(
            r"2^{7} = 128.000",
            font_size=30, color=ET_COLOR,
        )
        math_line3 = MathTex(
            r"\text{Ratio} = 1.01364...\;\text{(23.5 cents)}",
            font_size=28, color=COMMA_COLOR,
        )

        math_group = VGroup(math_line1, math_line2, math_line3)
        math_group.arrange(DOWN, buff=0.2, aligned_edge=LEFT)
        math_group.to_edge(DOWN, buff=0.5).shift(RIGHT * 1)
        self.add_fixed_in_frame_mobjects(math_group)

        self.play(Write(math_line1), run_time=0.8)
        self.play(Write(math_line2), run_time=0.8)
        self.play(Write(math_line3), run_time=0.8)
        self.wait(3)

        # ── Section 5: Compress to Circle (The Fix) ───────────
        debug = update_debug_overlay(
            self, debug, "5. COMPRESSION", "Equal temperament fix",
        )

        self.play(
            FadeOut(gap_label), FadeOut(math_group),
            FadeOut(gap_line),
            run_time=0.8,
        )
        self.remove_fixed_in_frame_mobjects(gap_label, math_group)

        fix_text = Text(
            "The Fix: Bend every note slightly",
            font_size=32, color=ET_COLOR,
        )
        fix_text.to_edge(UP, buff=0.4)
        self.add_fixed_in_frame_mobjects(fix_text)
        self.play(FadeIn(fix_text), run_time=0.5)

        # Flatten the spiral: move all points to z=0
        flat_pts = SpiralGeometry.flat_circle_points(
            radius=SPIRAL_RADIUS, num_points=NUM_STEPS + 1,
        )

        # Animate dots compressing to flat circle
        dot_anims = []
        for i, dot in enumerate(dots):
            if i < len(flat_pts):
                dot_anims.append(dot.animate.move_to(flat_pts[i]))

        seg_anims = []
        for i, seg in enumerate(segments):
            if i + 1 < len(flat_pts):
                new_seg = Line(
                    start=flat_pts[i], end=flat_pts[i + 1],
                    color=ET_COLOR, stroke_width=3,
                )
                seg_anims.append(Transform(seg, new_seg))

        label_anims = []
        for i, label in enumerate(labels_3d):
            if i < len(flat_pts):
                new_pos = flat_pts[i] + 0.4 * np.array([
                    np.cos(i * (7 / 12) * 2 * np.pi - np.pi / 2),
                    np.sin(i * (7 / 12) * 2 * np.pi - np.pi / 2),
                    0,
                ])
                label_anims.append(label.animate.move_to(new_pos))

        # Return to top-down view during compression
        self.move_camera(
            phi=0 * DEGREES, theta=-90 * DEGREES,
            run_time=2,
        )

        self.play(
            *dot_anims, *seg_anims, *label_anims,
            run_time=3,
            rate_func=smooth,
        )

        # Flash to show closure
        closed_circle = Circle(
            radius=SPIRAL_RADIUS, color=ET_COLOR,
            stroke_width=3, stroke_opacity=0.8,
        )
        self.play(Create(closed_circle), run_time=1)

        self.play(FadeOut(fix_text), run_time=0.5)
        self.remove_fixed_in_frame_mobjects(fix_text)

        # Final insight
        final_text = Text(
            "Equal Temperament: a closed circle\nwhere every note is slightly \"wrong\"",
            font_size=26, color=YELLOW, line_spacing=1.3,
        )
        final_text.to_edge(DOWN, buff=0.5)
        self.add_fixed_in_frame_mobjects(final_text)
        self.play(Write(final_text), run_time=1.2)
        self.wait(3)

        # Fade out
        hide_debug_overlay(self, debug)
        self.play(
            FadeOut(final_text),
            *[FadeOut(mob) for mob in self.mobjects],
            run_time=1,
        )
        self.remove_fixed_in_frame_mobjects(final_text)
        self.wait(0.5)
