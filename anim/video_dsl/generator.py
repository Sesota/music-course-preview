"""
Code generator for converting video specs to Manim Python code.
"""

import sys
import importlib.util
from pathlib import Path
from typing import Any, Optional, Union, List
from .models import Video, Scene
from .actions import Write, Create, FadeIn, FadeOut, Animate

from typing import TYPE_CHECKING

# Use TYPE_CHECKING import to avoid runtime circular imports while providing types
if TYPE_CHECKING:
    from .components import Component
else:
    Component = Any


class ManimGenerator:
    """Generates Manim Python code from Video specifications."""

    def __init__(self, video: Video):
        self.video = video
        self.indent = "    "
        self.scene_refs: dict[str, str] = {}  # Track component references across scenes

    def generate(self) -> str:
        """Generate complete Manim Python code."""
        parts = [
            self._generate_header(),
            self._generate_imports(),
            self._generate_class_def(),
            self._generate_construct_method(),
        ]
        return "\n\n".join(parts)

    def _generate_header(self) -> str:
        """Generate file header with docstring."""
        return f'''"""
Generated Manim scene: {self.video.title}
Pattern: {self.video.pattern}
Duration: ~{self.video.duration}s

This file was auto-generated from a video specification.
Do not edit directly - modify the .py spec file instead.
"""'''

    def _generate_imports(self) -> str:
        """Generate import statements."""
        return """from manim import *
from manim_voiceover import VoiceoverScene
from manim_utils import VoiceoverHelpers
from pattern_utils import ReferencePatternVisualizer
from animation_constants import Typography, AudioLevels
from pathlib import Path"""

    def _generate_class_def(self) -> str:
        """Generate class definition."""
        class_name = self._make_class_name(self.video.title)
        return f"""class {class_name}(VoiceoverScene):
    \"\"\"Generated scene for {self.video.title}\"\"\"
    pass"""

    def _generate_construct_method(self) -> str:
        """Generate the construct() method."""
        class_name = self._make_class_name(self.video.title)

        # Setup
        setup = f"""{self.indent}def construct(self):
{self.indent}{self.indent}# Setup voiceover
{self.indent}{self.indent}VoiceoverHelpers.setup_voiceover_service(self)
"""

        # Generate code for each scene
        scene_methods = []
        for i, scene in enumerate(self.video.scenes):
            scene_methods.append(self._generate_scene_method(scene, i))

        # Call each scene method
        scene_calls = "\n".join([
            f"{self.indent}{self.indent}self._scene_{scene.name}()"
            for scene in self.video.scenes
        ])

        construct = f"""{setup}
{scene_calls}

{self.indent}{self.indent}self.wait(0.5)"""

        # Prepend class definition line
        full_class = f"""class {class_name}(VoiceoverScene):
    \"\"\"Generated scene for {self.video.title}\"\"\"

{construct}

{chr(10).join(scene_methods)}"""

        return full_class

    def _generate_scene_method(self, scene: Scene, index: int) -> str:
        """Generate a method for a single scene."""
        method_name = f"_scene_{scene.name}"

        # Build method body
        body_lines = [
            f'{self.indent}{self.indent}"""Scene: {scene.name} ({scene.duration}s)"""'
        ]

        # Add voiceover context
        voiceover_text = scene.voiceover.replace('"', '\\"').replace('\n', ' ')
        body_lines.append(f'{self.indent}{self.indent}with self.voiceover(text="{voiceover_text}") as tracker:')

        # Generate visual actions
        for visual in scene.visuals:
            visual_code = self._generate_visual(visual, indent=3)
            body_lines.append(visual_code)

        # Add wait for remaining duration
        body_lines.append(f'{self.indent}{self.indent}{self.indent}self.wait(tracker.duration - 2)')

        # Handle transitions
        if scene.transitions.get("out"):
            transition = scene.transitions["out"]
            body_lines.append(f'\n{self.indent}{self.indent}# Transition out')
            body_lines.append(f'{self.indent}{self.indent}self.play(FadeOut(*self.mobjects))')

        method_body = "\n".join(body_lines)

        return f"""
{self.indent}def {method_name}(self):
{method_body}
"""

    def _generate_visual(self, visual, indent: int = 2) -> str:
        """Generate code for a visual action. Callers must pass appropriate target types (Component instances where applicable).

        This function centralizes type handling so helper methods can assume Component instances and avoid repeated isinstance checks.
        """
        indent_str = self.indent * indent

        # Determine whether the visual target is a raw code/string or a Component instance.
        try:
            target_is_str = isinstance(visual.target, str)
        except AttributeError:
            target_is_str = False
        if target_is_str:
            target_code = str(visual.target)
            var_name = "obj"
        else:
            target_code = self._get_component_code(visual.target)
            var_name = self._get_component_var(visual.target)

        if isinstance(visual, Write):
            target_code = self._get_component_code(visual.target)
            var_name = self._get_component_var(visual.target)
            return f"""{indent_str}{var_name} = {target_code}
{indent_str}self.play(Write({var_name}), run_time={visual.duration})"""

        elif isinstance(visual, Create):
            target_code = self._get_component_code(visual.target)
            var_name = self._get_component_var(visual.target)

            # Special handling for timeline (returns tuple)
            if "Timeline" in target_code:
                return f"""{indent_str}{var_name}, dots = {target_code}
{indent_str}timeline_structure = VGroup(*[obj for obj in {var_name} if obj != dots])
{indent_str}self.play(Create(timeline_structure), run_time={visual.duration})"""

            return f"""{indent_str}{var_name} = {target_code}
{indent_str}self.play(Create({var_name}), run_time={visual.duration})"""

        elif isinstance(visual, FadeIn):
            target_code = self._get_component_code(visual.target)
            var_name = self._get_component_var(visual.target)
            return f"""{indent_str}{var_name} = {target_code}
{indent_str}self.play(FadeIn({var_name}), run_time={visual.duration})"""

        elif isinstance(visual, FadeOut):
            var_name = self._get_component_var(visual.target)
            return f"{indent_str}self.play(FadeOut({var_name}), run_time={visual.duration})"

        elif isinstance(visual, Animate):
            # Generic animation - component defines behavior
            return f"{indent_str}# TODO: Implement animation for {visual.target}"

        return f"{indent_str}# TODO: Unsupported visual type {type(visual).__name__}"

    def _get_component_code(self, component: Union[str, 'Component']) -> str:
        """Get Manim code for a component or return raw string code."""
        if isinstance(component, str):
            return component
        return component.to_manim_code()

    def _get_component_var(self, component: Union[str, 'Component']) -> str:
        """Get variable name for a component or use string fallback name."""
        if isinstance(component, str):
            return component
        if component.ref_name:
            return component.ref_name
        return component.__class__.__name__.lower()

    def _make_class_name(self, title: str) -> str:
        """Convert title to a valid Python class name."""
        # Remove special characters and convert to PascalCase
        words = title.replace("-", " ").replace("_", " ").split()
        return "".join(word.capitalize() for word in words)


def load_video_spec(spec_path: Path) -> Optional[Video]:
    """Load a video specification from a Python file."""
    if not spec_path.exists():
        print(f"Error: File not found: {spec_path}")
        return None

    # Import the module
    spec = importlib.util.spec_from_file_location("video_spec", spec_path)
    if spec is None or spec.loader is None:
        print(f"Error: Could not load spec from {spec_path}")
        return None

    module = importlib.util.module_from_spec(spec)
    sys.modules["video_spec"] = module

    try:
        spec.loader.exec_module(module)
    except Exception as e:
        print(f"Error executing spec file: {e}")
        return None

    # Extract the 'video' variable
    try:
        video = module.video
    except AttributeError:
        print(f"Error: No 'video' variable found in {spec_path}")
        return None

    if not isinstance(video, Video):
        print(f"Error: 'video' variable is not a Video instance")
        return None

    return video
