# Minimal manim package stub
from typing import Any

class Scene: ...

class Mobject: ...

class VMobject(Mobject): ...

# Common manim constructors and helpers (typed as Any for now)
AnimationGroup: Any

def Create(*args: Any, **kwargs: Any) -> Any: ...

def FadeIn(*args: Any, **kwargs: Any) -> Any: ...

def FadeOut(*args: Any, **kwargs: Any) -> Any: ...

def Write(*args: Any, **kwargs: Any) -> Any: ...

def Text(*args: Any, **kwargs: Any) -> Any: ...

VGroup: Any

def Circle(*args: Any, **kwargs: Any) -> Any: ...

def Dot(*args: Any, **kwargs: Any) -> Any: ...

def Line(*args: Any, **kwargs: Any) -> Any: ...

def Rectangle(*args: Any, **kwargs: Any) -> Any: ...

def Arrow(*args: Any, **kwargs: Any) -> Any: ...

def Rotate(*args: Any, **kwargs: Any) -> Any: ...

def Transform(*args: Any, **kwargs: Any) -> Any: ...

def UpdateFromAlphaFunc(*args: Any, **kwargs: Any) -> Any: ...

def Succession(*args: Any, **kwargs: Any) -> Any: ...

def Wait(*args: Any, **kwargs: Any) -> Any: ...

def LaggedStart(*args: Any, **kwargs: Any) -> Any: ...

def GrowFromCenter(*args: Any, **kwargs: Any) -> Any: ...

# Constants
PI: float
TAU: float
ORIGIN: Any
LEFT: Any
RIGHT: Any
UP: Any
DOWN: Any
UL: Any
UR: Any
DL: Any
DR: Any
BOLD: Any
linear: Any

# Colors and extras used in project
BLUE: Any
WHITE: Any
YELLOW: Any
GREEN: Any
ORANGE: Any
PURPLE: Any
RED: Any
GRAY: Any
np: Any

# Provide basic Code type
def Code(*args: Any, **kwargs: Any) -> Any: ...

def Indicate(*args: Any, **kwargs: Any) -> Any: ...

class Animation: ...

DEGREES: Any
