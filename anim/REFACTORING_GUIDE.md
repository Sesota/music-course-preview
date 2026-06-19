"""
REFACTORING GUIDE: Using manim_utils.py

This guide shows how to refactor animation files to use the shared utilities.
The utilities are in `/anim/manim_utils.py` and provide:

1. Colors - Consistent color scheme
2. AnimationHelpers - Common animation patterns
3. TimelineHelpers - Timeline visualizations
4. ClockHelpers - Clock-based visualizations  
5. PatternHelpers - Sound pattern visualizations
6. VoiceoverHelpers - Voiceover integration

## Example Refactoring

### BEFORE (Original Code):
```python
# Creating a title
title = Text("What is a Cycle?", font_size=48, color=BLUE)
self.play(Write(title))
self.wait(1)
self.play(FadeOut(title))

# Creating a clock
clock = Circle(radius=2, color=WHITE, stroke_width=4)
center_dot = Dot(ORIGIN, color=WHITE)
self.play(Create(clock), Create(center_dot))

# Creating markers
markers = VGroup()
for i in range(4):
    angle = i * 90 * DEGREES
    start = 2 * np.array([np.cos(angle - PI/2), np.sin(angle - PI/2), 0])
    end = 1.8 * np.array([np.cos(angle - PI/2), np.sin(angle - PI/2), 0])
    markers.add(Line(start, end, color=YELLOW, stroke_width=6))
```

### AFTER (Using Utilities):
```python
from manim_utils import Colors, AnimationHelpers, ClockHelpers, VoiceoverHelpers

# Creating a title
AnimationHelpers.create_title_sequence(self, "What is a Cycle?", duration=1)

# Creating a clock
clock, center_dot = ClockHelpers.create_clock(radius=2)
self.play(Create(clock), Create(center_dot))

# Creating markers
major_markers, _ = ClockHelpers.create_clock_markers(radius=2, num_major=4)
self.play(Create(major_markers))
```

## Benefits of Refactoring

✅ **Reduced Code Duplication**: Common patterns defined once
✅ **Improved Readability**: Clear, descriptive method names
✅ **Consistent Styling**: Colors and sizes defined in one place
✅ **Easier Maintenance**: Changes in one place affect all animations
✅ **Better Testing**: Utilities can be tested independently

## How to Refactor Gradually

1. **Don't break working code** - Refactor one scene at a time
2. **Test after each change** - Run `manim -ql file.py SceneName`
3. **Keep old code commented** - Easy to revert if needed
4. **Start with simple patterns** - Titles, colors, basic shapes first

## Common Refactoring Patterns

### Pattern 1: Consistent Colors
```python
# OLD: color=BLUE, color=YELLOW, color=RED (scattered everywhere)
# NEW: color=Colors.CYCLE, color=Colors.BEAT, color=Colors.EVENT
```

### Pattern 2: Title Sequences
```python
# OLD: 8-10 lines of title setup
# NEW: AnimationHelpers.create_title_sequence(self, "Title", "Subtitle")
```

### Pattern 3: Code Display
```python
# OLD: Text('s("bd*4")', font="Monospace", font_size=32, color=ORANGE)
# NEW: AnimationHelpers.create_code_display('s("bd*4")')
```

### Pattern 4: Voiceover Setup
```python
# OLD: 
# from manim_voiceover.services.gtts import GTTSService
# self.set_speech_service(GTTSService(lang="en", tld="com"))
# 
# NEW:
VoiceoverHelpers.setup_voiceover_service(self)
```

### Pattern 5: Clock Creation
```python
# OLD: 20+ lines to create clock, markers, labels
# NEW:
clock, center = ClockHelpers.create_clock()
markers, _ = ClockHelpers.create_clock_markers(radius=2, num_major=4)
labels = ClockHelpers.create_clock_labels(radius=2.7, num_labels=4)
```

## Refactoring Checklist

When refactoring a scene:

- [ ] Import utilities: `from manim_utils import *`
- [ ] Replace color constants with `Colors.*`
- [ ] Use `AnimationHelpers` for titles and text
- [ ] Use `ClockHelpers` for clock visualizations
- [ ] Use `TimelineHelpers` for timeline visualizations
- [ ] Use `VoiceoverHelpers` for voiceover setup
- [ ] Test the scene: `manim -ql file.py SceneName`
- [ ] Compare output with original
- [ ] Commit changes when satisfied

## Next Steps

1. **Review manim_utils.py** to see available helpers
2. **Start with one scene** - Pick the simplest one first
3. **Refactor incrementally** - One helper method at a time
4. **Test frequently** - After every change
5. **Document improvements** - Note what works well

The utilities are designed to make your code more maintainable without
changing functionality. Take your time and refactor gradually!
