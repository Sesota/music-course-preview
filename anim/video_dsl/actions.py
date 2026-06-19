"""Action classes for the declarative video DSL runtime."""

from __future__ import annotations

from typing import Any, Optional, Union

from .models import Visual

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .components import Component
else:
    Component = Any


class Write(Visual):
    """Write/draw text or component with animation."""

    target: Union[str, "Component"]
    duration: float = 1.0


class Create(Visual):
    """Create/draw a component (typically for shapes and diagrams)."""

    target: "Component"
    duration: float = 2.0


class FadeIn(Visual):
    """Fade in a component."""

    target: Union[str, "Component"]
    duration: float = 0.5


class FadeOut(Visual):
    """Fade out a component."""

    target: Union[str, "Component"]
    duration: float = 0.5


class Animate(Visual):
    """Generic animation hook for advanced components."""

    target: "Component"
    params: Optional[dict[str, Any]] = None
