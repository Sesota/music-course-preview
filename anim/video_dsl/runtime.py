"""Run-time execution support for the declarative video DSL."""

from __future__ import annotations

from contextlib import ExitStack, contextmanager
from pathlib import Path
from typing import Dict, Optional, Union

from manim import Code, Create as ManimCreate
from manim import FadeIn as ManimFadeIn
from manim import FadeOut as ManimFadeOut
from manim import Write as ManimWrite
from manim import DOWN, LEFT, UP, UL, Text, VGroup, ThreeDScene
from manim.mobject.mobject import Mobject
from manim_voiceover import VoiceoverScene

from anim.manim_utils import VoiceoverHelpers

from .actions import Animate, Create, FadeIn, FadeOut, Visual, Write
from .components import Component
from .models import Scene, Video

_PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
_AUDIO_DIR = _PROJECT_ROOT / "public/anim/audio"


class _StackedAudioContext:
    """Context manager that chains multiple pattern audio playbacks."""

    def __init__(self, contexts):
        self._contexts = contexts
        self._stack = ExitStack()
        self.duration = 0.0

    def __enter__(self):
        for ctx, start_after in self._contexts:
            tracker = self._stack.enter_context(ctx)
            self.duration = max(self.duration, start_after + tracker.duration)
        return self

    def __exit__(self, exc_type, exc, tb):
        return self._stack.__exit__(exc_type, exc, tb)


class DeclarativeScene(VoiceoverScene):
    """Base Manim scene that knows how to execute a declarative video spec."""

    video: Video | None = None

    _component_refs: Dict[str, Mobject]
    _active_audio_debug_group: Optional[VGroup] = None
    _audio_debug_updater: Optional[object] = None
    _audio_debug_schedule: list[dict]
    _audio_debug_scene_start: Optional[float] = None
    _audio_debug_scene_duration: Optional[float] = None
    _audio_debug_active_ids: tuple[int, ...]
    _audio_debug_next_id: int
    _auto_layout_state: Optional[dict]

    _DEFAULT_DURATIONS = {
        Write: 1.0,
        FadeIn: 0.5,
        FadeOut: 0.5,
        Create: 2.0,
        Animate: 1.0,
    }

    def __init_subclass__(cls, **kwargs):  # type: ignore[override]
        super().__init_subclass__(**kwargs)
        if cls.__name__ in {"DeclarativeScene", "DeclarativeThreeDScene"}:
            return
        try:
            if cls.video is None:
                raise TypeError(
                    "DeclarativeScene subclasses must define a class-level `video` attribute"
                )
        except AttributeError:
            raise TypeError(
                "DeclarativeScene subclasses must define a class-level `video` attribute"
            )

    def construct(self) -> None:  # pragma: no cover - executed by Manim
        if self.video is None:
            raise ValueError("DeclarativeScene requires a bound Video specification")

        self.video.validate_scenes()
        VoiceoverHelpers.setup_voiceover_service(self)

        self._component_refs = {}

        for scene in self.video.scenes:
            self._render_scene(scene)

        self.wait(0.5)

    def _render_scene(self, scene: Scene) -> None:
        total_elapsed = 0.0
        self._reset_auto_layout()

        scene_label = Text(
            f"Scene: {scene.name}",
            font_size=26,
            color="#B0B0B0",
        )
        scene_label.to_corner(UL, buff=0.3)
        scene_label.set_opacity(0.8)

        audio_debug = self._create_audio_debug_group(scene_label, scene.audio)
        fade_ins = [ManimFadeIn(scene_label, run_time=0.2)]
        if audio_debug is not None:
            fade_ins.append(ManimFadeIn(audio_debug, run_time=0.2))
        self.play(*fade_ins)

        with self._voiceover_context(scene.voiceover) as voiceover_tracker:
            voiceover_duration = voiceover_tracker.duration if voiceover_tracker else None
            self._activate_audio_debug(
                audio_debug,
                scene.audio,
                scene.duration,
                voiceover_duration=voiceover_duration,
            )
            audio_context = (
                self._audio_context(
                    scene.audio, scene.duration, voiceover_duration=voiceover_duration
                )
                if scene.audio
                else None
            )
            if audio_context is not None:
                audio_context.__enter__()
                audio_tracker = audio_context
            else:
                audio_tracker = None

            for visual in scene.visuals:
                total_elapsed += self._execute_visual(visual)

            max_tracker_duration = 0
            if voiceover_tracker is not None:
                max_tracker_duration = max(max_tracker_duration, voiceover_tracker.duration)
            if audio_tracker is not None:
                max_tracker_duration = max(max_tracker_duration, audio_tracker.duration)

            leftover = max(max_tracker_duration - total_elapsed, 0)
            if leftover > 0:
                self.wait(leftover)

        if audio_context is not None:
            audio_context.__exit__(None, None, None)

        self._deactivate_audio_debug()

        fade_outs = [ManimFadeOut(scene_label, run_time=0.2)]
        if audio_debug is not None:
            fade_outs.append(ManimFadeOut(audio_debug, run_time=0.2))
        self.play(*fade_outs)

        if scene.transitions.get("out", True):
            remaining_mobjects = [m for m in self.mobjects if m is not scene_label and m is not audio_debug]
            if remaining_mobjects:
                self.play(ManimFadeOut(*remaining_mobjects, run_time=0.3))

    def _voiceover_context(self, text: str):
        if text:
            with self.voiceover(text=text) as tracker:
                yield tracker
        else:
            yield None

    def _audio_context(
        self,
        audio_playbacks,
        scene_duration: float,
        *,
        voiceover_duration: float | None = None,
    ):
        """Create audio playback context for scene audio."""

        if not audio_playbacks:
            return None

        contexts = []
        ordered = sorted(audio_playbacks, key=lambda pb: pb.start_after)
        for playback in ordered:
            audio_path = self._resolve_audio_path(playback.file)
            start_after = self._resolve_playback_start(playback, voiceover_duration)
            stop_after = playback.duration
            if stop_after is None and scene_duration is not None:
                remaining = scene_duration - start_after
                stop_after = remaining if remaining > 0 else None

            pattern_text = playback.pattern
            if not pattern_text and playback.pattern_request is not None:
                pattern_text = playback.pattern_request.pattern
            ctx = VoiceoverHelpers.pattern_audio_asset(
                self,
                audio_path=audio_path,
                gain=playback.gain,
                start_after=start_after,
                stop_after=stop_after,
                fade_out=playback.fade_out if playback.fade_out is not None else 0.25,
                debug_pattern=pattern_text,
                register_debug=False,
            )
            contexts.append((ctx, start_after))

        return _StackedAudioContext(contexts)

    def _resolve_audio_path(self, path_value: str) -> Path:
        audio_path = Path(path_value)
        if not audio_path.is_absolute():
            candidate = _AUDIO_DIR / audio_path
            if candidate.exists():
                audio_path = candidate
        if audio_path.exists():
            return audio_path

        from anim.reference_scene_utils import get_pattern_audio_path

        video = self.video
        if video is None:
            return _AUDIO_DIR / "missing.wav"
        fallback: Path = get_pattern_audio_path(video.pattern, short=True)
        if not fallback.exists():
            fallback = get_pattern_audio_path(video.pattern, short=False)
        return fallback

    def _create_audio_debug_group(self, scene_label: Text, audio_playbacks) -> VGroup:
        files, patterns = self._format_audio_debug_content(audio_playbacks)
        file_code = self._make_code_block("Audio Sources", files, language="text")
        pattern_code = self._make_code_block("Patterns", patterns, language="javascript")
        group = VGroup(file_code, pattern_code).arrange(DOWN, aligned_edge=LEFT, buff=0.1)
        group.align_to(scene_label, LEFT)
        group.next_to(scene_label, DOWN, aligned_edge=LEFT, buff=0.1)
        group.set_opacity(0.9)
        group._file_code_block = file_code
        group._pattern_code_block = pattern_code
        group._anchor_label = scene_label
        return group

    def _format_audio_debug_content(self, audio_playbacks):
        if not audio_playbacks:
            return ["N/A"], ["N/A"]

        file_names = []
        patterns = []
        for playback in audio_playbacks:
            if playback.file:
                file_names.append(Path(playback.file).name)
            pattern = playback.pattern
            if not pattern and getattr(playback, "pattern_request", None) is not None:
                pattern = playback.pattern_request.pattern
            if pattern:
                patterns.append(pattern)

        unique_files = list(dict.fromkeys(file_names)) or ["N/A"]
        unique_patterns = list(dict.fromkeys(patterns)) or ["N/A"]
        return unique_files, unique_patterns

    def _make_code_block(self, label: str, lines, *, language: str) -> Code:
        header = f"// {label}"
        body = "\n".join(lines)
        if not body.strip():
            body = "N/A"
        code = Code(
            code_string=f"{header}\n{body}",
            language=language,
            tab_width=4,
            add_line_numbers=False,
            background="rectangle",
        )
        code.scale(0.45)
        code._debug_label = label
        code._debug_language = language
        code._debug_lines = list(lines) if lines else ["N/A"]
        return code

    def _activate_audio_debug(
        self,
        group: VGroup | None,
        audio_playbacks,
        scene_duration: float,
        *,
        voiceover_duration: float | None = None,
    ) -> None:
        self._active_audio_debug_group = group
        self._audio_debug_schedule: list[dict] = []
        self._audio_debug_scene_start = self.time
        self._audio_debug_scene_duration = scene_duration
        self._audio_debug_active_ids: tuple[int, ...] = ()
        self._audio_debug_next_id = 0
        if group is not None:
            def _debug_updater(mobj, dt):
                self._sync_audio_debug_to_time()

            group.add_updater(_debug_updater)
            self._audio_debug_updater = _debug_updater
        else:
            self._audio_debug_updater = None
        self._set_audio_debug_content(["N/A"], ["N/A"], animate=False)
        if audio_playbacks:
            for playback in audio_playbacks:
                self._register_audio_debug_from_playback(
                    playback,
                    scene_duration,
                    voiceover_duration=voiceover_duration,
                )
        self._sync_audio_debug_to_time()

    def _deactivate_audio_debug(self) -> None:
        group = getattr(self, "_active_audio_debug_group", None)
        updater = getattr(self, "_audio_debug_updater", None)
        if group is not None and updater is not None:
            group.remove_updater(updater)
        self._active_audio_debug_group = None
        self._audio_debug_updater = None
        self._audio_debug_schedule = []
        self._audio_debug_active_ids = ()
        self._audio_debug_scene_duration = None
        self._audio_debug_next_id = 0

    def _register_audio_debug_from_playback(
        self,
        playback,
        scene_duration: float | None,
        *,
        voiceover_duration: float | None = None,
    ) -> None:
        if playback is None:
            return
        start_after = self._resolve_playback_start(playback, voiceover_duration)
        duration = playback.duration
        if duration is None and scene_duration is not None:
            duration = max(scene_duration - start_after, 0.0)
        file_name = Path(playback.file).name if getattr(playback, "file", None) else "N/A"
        pattern_text = playback.pattern
        if not pattern_text and getattr(playback, "pattern_request", None) is not None:
            pattern_text = playback.pattern_request.pattern
        self.register_audio_debug_window(
            start_after=start_after,
            duration=duration,
            audio_file=file_name,
            pattern_text=pattern_text,
        )

    @staticmethod
    def _resolve_playback_start(playback, voiceover_duration: float | None) -> float:
        start_after = getattr(playback, "start_after", 0.0) or 0.0
        sync_with = getattr(playback, "sync_with", None)
        if sync_with == "voiceover_end" and voiceover_duration is not None:
            start_after += voiceover_duration
        return start_after

    def register_audio_debug_window(
        self,
        *,
        start_after: float = 0.0,
        duration: float | None = None,
        audio_file: str | None = None,
        pattern_text: str | None = None,
    ) -> None:
        schedule = getattr(self, "_audio_debug_schedule", None)
        scene_start = getattr(self, "_audio_debug_scene_start", None)
        if schedule is None or scene_start is None:
            return
        current_elapsed = self._current_scene_elapsed()
        start = max(current_elapsed + (start_after or 0.0), 0.0)
        effective_duration = duration
        if effective_duration is None:
            scene_duration = getattr(self, "_audio_debug_scene_duration", None)
            if scene_duration is not None:
                effective_duration = max(scene_duration - start, 0.0)
            else:
                effective_duration = 0.0
        end = start + effective_duration if effective_duration and effective_duration > 0 else start + 1e-3
        entry = {
            "id": self._audio_debug_next_id,
            "start": start,
            "end": end,
            "file": audio_file or "N/A",
            "pattern": pattern_text or "N/A",
        }
        self._audio_debug_next_id += 1
        schedule.append(entry)
        schedule.sort(key=lambda item: item["start"])

    def _current_scene_elapsed(self) -> float:
        scene_start = getattr(self, "_audio_debug_scene_start", None)
        if scene_start is None:
            return 0.0
        return max(self.time - scene_start, 0.0)

    def _sync_audio_debug_to_time(self) -> None:
        schedule = getattr(self, "_audio_debug_schedule", [])
        if not schedule:
            if getattr(self, "_audio_debug_active_ids", None):
                self._set_audio_debug_content(["N/A"], ["N/A"], animate=False)
                self._audio_debug_active_ids = ()
            return
        elapsed = self.time - getattr(self, "_audio_debug_scene_start", self.time)
        active = [
            item
            for item in schedule
            if item["start"] <= elapsed < item["end"]
        ]
        active_ids = tuple(item["id"] for item in active)
        if active_ids == getattr(self, "_audio_debug_active_ids", None):
            return
        self._audio_debug_active_ids = active_ids
        if active:
            files = [item["file"] for item in active]
            patterns = [item["pattern"] for item in active]
        else:
            files = ["N/A"]
            patterns = ["N/A"]
        self._set_audio_debug_content(files, patterns, animate=False)

    def _set_audio_debug_content(self, files, patterns, *, animate: bool = False) -> None:
        group = getattr(self, "_active_audio_debug_group", None)
        if group is None:
            return
        file_code = getattr(group, "_file_code_block", None)
        pattern_code = getattr(group, "_pattern_code_block", None)
        self._update_code_block(file_code, files)
        self._update_code_block(pattern_code, patterns)
        self._realign_audio_debug_group()

    def _update_code_block(self, code_block, lines) -> None:
        if code_block is None:
            return
        normalized = [line if line else "N/A" for line in lines] or ["N/A"]
        current = getattr(code_block, "_debug_lines", None)
        if current == normalized:
            return
        label = getattr(code_block, "_debug_label", "Audio")
        language = getattr(code_block, "_debug_language", "text")
        replacement = self._make_code_block(label, normalized, language=language)
        replacement.move_to(code_block)
        code_block.become(replacement)
        setattr(code_block, "_debug_lines", normalized)

    def _realign_audio_debug_group(self) -> None:
        group = getattr(self, "_active_audio_debug_group", None)
        if group is None:
            return
        anchor = getattr(group, "_anchor_label", None)
        if anchor is None:
            return
        group.arrange(DOWN, aligned_edge=LEFT, buff=0.1)
        group.align_to(anchor, LEFT)
        group.next_to(anchor, DOWN, aligned_edge=LEFT, buff=0.1)

    def show_debug_audio_info(
        self,
        *,
        pattern_text: str | None,
        audio_file: str | None,
        animate: bool = True,
    ) -> None:
        files = [audio_file] if audio_file else ["N/A"]
        patterns = [pattern_text] if pattern_text else ["N/A"]
        self._set_audio_debug_content(files, patterns, animate=animate)

    def _reset_auto_layout(self) -> None:
        self._auto_layout_state = {
            "header_next_y": 3.4,
            "main_next_y": 0.6,
            "code_next_y": -2.6,
            "bounds": [],
        }

    def _apply_auto_layout(self, target: Mobject) -> None:
        if not getattr(target, "_auto_layout_enabled", False):
            return

        try:
            state = self._auto_layout_state
        except AttributeError:
            self._reset_auto_layout()
            state = self._auto_layout_state
        if state is None:
            self._reset_auto_layout()
            state = self._auto_layout_state
        assert state is not None
        role = getattr(target, "_auto_layout_role", None) or "main"
        role_key = f"{role}_next_y"
        if role_key not in state:
            role = "main"
            role_key = "main_next_y"
        next_y = state.get(role_key, 0.6)
        target.move_to(UP * next_y)
        spacing = target.height + 0.35
        state[role_key] = next_y - spacing
        self._resolve_auto_layout_overlap(target, state, role_key, spacing)
        self._validate_auto_layout(target)

    def _validate_auto_layout(self, target: Mobject) -> None:
        if not getattr(target, "_auto_layout_enabled", False):
            return
        frame_left = -self.camera.frame_width / 2
        frame_right = self.camera.frame_width / 2
        frame_bottom = -self.camera.frame_height / 2
        frame_top = self.camera.frame_height / 2
        left = target.get_left()[0]
        right = target.get_right()[0]
        bottom = target.get_bottom()[1]
        top = target.get_top()[1]
        if left < frame_left or right > frame_right or bottom < frame_bottom or top > frame_top:
            raise ValueError(
                "Auto layout placed element outside frame bounds. "
                "Set position explicitly or reduce component size."
            )
        bounds = getattr(self, "_auto_layout_state", {}).get("bounds", [])
        for idx, (b_left, b_right, b_bottom, b_top) in enumerate(bounds):
            overlap_x = left < b_right and right > b_left
            overlap_y = bottom < b_top and top > b_bottom
            if overlap_x and overlap_y:
                raise ValueError(
                    "Auto layout detected overlapping components. "
                    "Assign layout_role or position to separate them."
                )
        bounds.append((left, right, bottom, top))

    def _resolve_auto_layout_overlap(
        self,
        target: Mobject,
        state: dict,
        role_key: str,
        spacing: float,
    ) -> None:
        bounds = state.get("bounds", [])
        if not bounds:
            return
        buffer = 0.3
        for _ in range(6):
            left = target.get_left()[0]
            right = target.get_right()[0]
            bottom = target.get_bottom()[1]
            top = target.get_top()[1]
            overlaps = [
                (b_left, b_right, b_bottom, b_top)
                for (b_left, b_right, b_bottom, b_top) in bounds
                if left < b_right and right > b_left and bottom < b_top and top > b_bottom
            ]
            if not overlaps:
                return
            lowest_bottom = min(b_bottom for (_, _, b_bottom, _) in overlaps)
            shift = top - (lowest_bottom - buffer)
            if shift <= 0:
                return
            target.shift(DOWN * shift)
            state[role_key] = target.get_center()[1] - spacing


class DeclarativeThreeDScene(DeclarativeScene, ThreeDScene):
    """3D-capable declarative scene with voiceover support."""

    pass
