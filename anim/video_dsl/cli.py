"""CLI interface for the runtime-based video DSL."""

from __future__ import annotations

import importlib.util
import inspect
import shutil
import subprocess
import sys
from pathlib import Path
from types import ModuleType
from typing import Optional, Type

import click

from .actions import Animate
from .audio_utils import (
    PatternAudioRequest,
    dedupe_requests,
    ensure_audio_asset,
)
from .components import Component
from .models import Video
from .runtime import DeclarativeScene


@click.command()
@click.argument("video_spec", type=click.Path(exists=True))
@click.option(
    "--render",
    "-r",
    is_flag=True,
    help="Render the spec immediately using manim",
)
@click.option(
    "--scene-class",
    "-c",
    help="Explicit DeclarativeScene subclass to render (defaults to first one found)",
)
@click.option(
    "--quality",
    "-q",
    type=click.Choice(["l", "m", "h"], case_sensitive=False),
    default="l",
    show_default=True,
    help="Manim quality preset (maps to -q flag)",
)
@click.option(
    "--preview",
    is_flag=True,
    help="Pass --preview to manim after rendering",
)
@click.option(
    "--media-dir",
    type=click.Path(),
    help="Override manim's media output directory",
)
@click.option(
    "--disable-caching",
    is_flag=True,
    help="Pass --disable_caching to manim",
)
@click.option(
    "--use-wrapper",
    is_flag=True,
    help="Use run_manim_with_limit.sh wrapper if available (memory capping)",
)
@click.option(
    "--preload-audio",
    type=click.Choice(["auto", "force", "skip"], case_sensitive=False),
    default="auto",
    show_default=True,
    help="Pre-render layer stems before rendering (force regenerates, skip disables)",
)
def main(
    video_spec: str,
    render: bool,
    scene_class: Optional[str],
    quality: str,
    preview: bool,
    media_dir: Optional[str],
    disable_caching: bool,
    use_wrapper: bool,
    preload_audio: str,
):
    """Validate and optionally render a declarative video spec."""

    spec_path = Path(video_spec).resolve()
    module = _load_spec_module(spec_path)
    video = _extract_video(module, spec_path)

    try:
        video.validate_scenes()
    except ValueError as exc:  # pragma: no cover - validation errors are user-facing
        click.echo(f"Error: invalid video specification: {exc}", err=True)
        sys.exit(1)

    scene_cls = _select_scene_class(module, scene_class)

    click.echo(f"✓ Spec '{spec_path.name}' validated (scene: {scene_cls.__name__})")

    preload_mode = preload_audio.lower()
    if preload_mode != "skip":
        _preload_audio_assets(video, mode=preload_mode)

    if not render:
        click.echo("Use --render to invoke manim.")
        return

    _run_manim(
        spec_path,
        scene_cls.__name__,
        quality.lower(),
        preview,
        media_dir,
        disable_caching,
        use_wrapper,
    )


def _preload_audio_assets(video: Video, mode: str) -> None:
    requests = dedupe_requests(_collect_audio_requests(video))
    if not requests:
        return

    click.echo(f"🎧 Preloading {len(requests)} audio stem(s) ({mode})")
    force = mode == "force"
    for request in requests:
        try:
            ensure_audio_asset(request, force=force)
        except Exception as exc:
            click.echo(
                f"Error while rendering audio for pattern '{request.pattern}': {exc}",
                err=True,
            )
            sys.exit(1)


def _collect_audio_requests(video: Video) -> list[PatternAudioRequest]:
    requests: list[PatternAudioRequest] = []
    for scene in video.scenes:
        for visual in scene.visuals:
            component = _component_from_visual(visual)
            if component is None:
                continue
            try:
                requests.extend(component.audio_requirements())
            except Exception as exc:
                raise RuntimeError(
                    f"Failed to collect audio requirements for scene '{scene.name}': {exc}"
                ) from exc

        for playback in scene.audio:
            pr = getattr(playback, "pattern_request", None)
            if pr is not None:
                requests.append(pr)

    return requests


def _component_from_visual(visual) -> Component | None:
    target = None
    if isinstance(visual, Animate):
        target = visual.target
    else:
        target = getattr(visual, "target", None)
    if isinstance(target, Component):
        return target
    return None


def _load_spec_module(spec_path: Path) -> ModuleType:
    spec = importlib.util.spec_from_file_location("video_spec_runtime", spec_path)
    if spec is None or spec.loader is None:
        click.echo(f"Error: could not load spec from {spec_path}", err=True)
        sys.exit(1)

    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module

    try:
        spec.loader.exec_module(module)
    except Exception as exc:  # pragma: no cover - surfaces user errors
        click.echo(f"Error executing spec file: {exc}", err=True)
        sys.exit(1)

    return module


def _extract_video(module: ModuleType, spec_path: Path) -> Video:
    try:
        video = module.video
    except AttributeError:
        click.echo(f"Error: spec '{spec_path}' must define a top-level `video` variable", err=True)
        sys.exit(1)

    if not isinstance(video, Video):
        click.echo("Error: `video` must be an instance of video_dsl.models.Video", err=True)
        sys.exit(1)

    return video


def _select_scene_class(module: ModuleType, preferred: Optional[str]) -> Type[DeclarativeScene]:
    candidates = [
        cls
        for _, cls in inspect.getmembers(module, inspect.isclass)
        if issubclass(cls, DeclarativeScene) and cls is not DeclarativeScene
    ]

    if preferred:
        for cls in candidates:
            if cls.__name__ == preferred:
                return cls
        click.echo(f"Error: scene class '{preferred}' not found in spec", err=True)
        sys.exit(1)

    if not candidates:
        click.echo(
            "Error: spec must define at least one DeclarativeScene subclass (e.g., `class LessonScene(DeclarativeScene): ...`)",
            err=True,
        )
        sys.exit(1)

    return candidates[0]


def _run_manim(
    spec_path: Path,
    scene_name: str,
    quality: str,
    preview: bool,
    media_dir: Optional[str],
    disable_caching: bool,
    use_wrapper: bool,
) -> None:
    # Determine render command
    # Look for wrapper in spec parent or one level up (anim/ dir)
    wrapper_script = spec_path.parent / "run_manim_with_limit.sh"
    if not wrapper_script.exists():
        wrapper_script = spec_path.parent.parent / "run_manim_with_limit.sh"

    if use_wrapper and wrapper_script.exists():
        cmd = [str(wrapper_script)]
    else:
        manim_bin = shutil.which("manim")
        if manim_bin:
            cmd = [manim_bin]
        else:
            cmd = [sys.executable, "-m", "manim"]

    # Build argument list
    if media_dir:
        # Resolve relative to current working directory, not spec location
        media_path_abs = Path(media_dir).resolve()
        cmd.extend(["--media_dir", str(media_path_abs)])
    if disable_caching:
        cmd.append("--disable_caching")
    cmd.extend([f"-q{quality}", str(spec_path), scene_name])
    if preview:
        cmd.append("--preview")

    click.echo("Running: " + " ".join(cmd))
    try:
        subprocess.run(cmd, check=True, cwd=spec_path.parent)
    except subprocess.CalledProcessError as exc:  # pragma: no cover - passes through to user
        click.echo(f"Manim exited with status {exc.returncode}", err=True)
        sys.exit(exc.returncode)

    # Auto-copy output if media_dir was used and differs from default
    if media_dir:
        media_path_abs = Path(media_dir).resolve()
        _copy_output_to_legacy_name(spec_path, scene_name, quality, str(media_path_abs))


def _copy_output_to_legacy_name(
    spec_path: Path,
    scene_name: str,
    quality: str,
    media_dir: str,
) -> None:
    """Copy rendered files to the legacy scene name convention if needed."""

    # Detect the legacy scene name pattern (e.g., LinearToCircularMorph from lesson01_reference_morph.py)
    spec_stem = spec_path.stem  # e.g., "lesson01_reference_morph"
    quality_dir = f"{480 if quality == 'l' else 720 if quality == 'm' else 1080}p{15 if quality == 'l' else 30}"

    media_path = Path(media_dir).resolve()
    output_dir = media_path / "videos" / spec_stem / quality_dir

    if not output_dir.exists():
        return  # Nothing to copy

    # Check if we already have a legacy file to overwrite
    existing_legacy = list(output_dir.glob("*.mp4"))
    if not existing_legacy:
        return

    # Find the rendered scene file
    rendered_mp4 = output_dir / f"{scene_name}.mp4"
    rendered_srt = output_dir / f"{scene_name}.srt"
    rendered_wav = output_dir / f"{scene_name}.wav"

    if not rendered_mp4.exists():
        return

    # Find the legacy filename (first .mp4 that isn't the current scene name)
    legacy_name = None
    for candidate in existing_legacy:
        if candidate.stem != scene_name:
            legacy_name = candidate.stem
            break

    if not legacy_name:
        return  # No legacy file to replace

    legacy_mp4 = output_dir / f"{legacy_name}.mp4"
    legacy_srt = output_dir / f"{legacy_name}.srt"
    legacy_wav = output_dir / f"{legacy_name}.wav"

    # Copy files
    import shutil as sh
    sh.copy2(rendered_mp4, legacy_mp4)
    click.echo(f"✓ Copied {rendered_mp4.name} → {legacy_mp4.name}")

    if rendered_srt.exists():
        sh.copy2(rendered_srt, legacy_srt)
        click.echo(f"✓ Copied {rendered_srt.name} → {legacy_srt.name}")

    if rendered_wav.exists():
        sh.copy2(rendered_wav, legacy_wav)
        click.echo(f"✓ Copied {rendered_wav.name} → {legacy_wav.name}")


if __name__ == "__main__":
    main()
