# Animation Spec: Reference Pattern - Circular Cycle View

**File**: `anim/lesson01_reference_circular.py`
**Scene Class**: `ReferenceCircular`
**Duration**: 30-35 seconds
**Resolution**: 720p30
**Voiceover**: Yes (extensive)
**Audio**: Pattern `"bd*4, ~ sn ~ sn, hh*8"` plays during visualization

---

## Educational Goal

Learners will understand that patterns loop continuously - the end connects back to the beginning. By seeing three concentric circles with events as dots, they'll grasp that all layers synchronize to complete one cycle together.

---

## Scene Breakdown

### [0-5s] Introduction
- Fade in title: "The Cycle View"
- Three concentric circles appear
- **Voiceover**: "Now let's see the same pattern as a cycle - a continuous loop."

### [5-12s] Populate Circles
- Inner circle (radius 1.5): Kick drum dots (blue, 4 dots)
- Middle circle (radius 2.0): Snare dots (yellow, 2 dots at 90° and 270°)
- Outer circle (radius 2.5): Hi-hat dots (gray, 8 dots)
- Animate dots appearing in rhythm
- **Voiceover**: "The inner circle is kick, middle is snare, outer is hi-hat."

### [12-22s] Rotating Playhead
- Clock hand appears from center
- Rotates clockwise, completing one full rotation
- **AUDIO SYNC**: Pattern audio plays
- Dots light up as hand passes
- **Voiceover**: "Watch the playhead sweep around. One rotation equals one cycle."

### [22-28s] Speed Variation
- Rotation speeds up (higher CPS)
- Then slows down (lower CPS)
- **Voiceover**: "Faster rotation means higher tempo, but the pattern stays the same."

### [28-35s] Loop Emphasis
- Playhead completes 2-3 rotations rapidly
- Fade out
- **Voiceover**: "The cycle repeats continuously - this is the heart of Strudel."

---

## Visual Elements (3Blue1Brown Minimal)

### Colors
- **Kick circle & dots**: `#58C4DD` (blue)
- **Snare circle & dots**: `#FFFF00` (yellow)
- **Hi-hat circle & dots**: `#AAAAAA` (light gray)
- **Circles**: Same colors, 0.5 opacity, stroke width 3
- **Playhead**: `#FFFFFF` (white), stroke width 6
- **Background**: `#000000` (black)

### Layout
- Circles centered on screen
- Radii: 1.5, 2.0, 2.5
- Dots: radius 0.15
- Playhead: Line from center to radius 2.7 with arrow tip

### Motion
- Rotation: Smooth, constant angular velocity
- Dot highlights: Scale to 1.4 when active, quick (0.1s)

---

## Technical Implementation

### Required Helpers (Existing)
```python
from manim_utils import Colors
# Extend CycleClock pattern from lesson01_cycle_clock.py
```

### New Functions Needed
```python
def create_cycle_view(pattern, radii=[1.5, 2.0, 2.5]):
    """
    Create concentric circles with event dots
    """
    circles = VGroup()
    dots = VGroup()

    # Parse pattern to get event positions
    layers = parse_mini_notation(pattern)

    for i, (layer_events, radius) in enumerate(zip(layers, radii)):
        circle = Circle(radius=radius, color=COLORS[i])
        circles.add(circle)

        for event_time in layer_events:
            angle = event_time * TAU  # Full rotation = TAU radians
            pos = radius * np.array([np.cos(angle), np.sin(angle), 0])
            dot = Dot(pos, color=COLORS[i], radius=0.15)
            dots.add(dot)

    return VGroup(circles, dots)

def create_playhead(length=2.7):
    """
    Create rotating playhead (clock hand)
    """
    line = Line(ORIGIN, length * UP, color=WHITE, stroke_width=6)
    line.add_tip()
    return line
```

### Code Skeleton

```python
from manim import *
from manim_voiceover import VoiceoverScene
from manim_voiceover.services.gtts import GTTSService

class ReferenceCircular(VoiceoverScene):
    def construct(self):
        self.set_speech_service(GTTSService())

        # [0-5s] Title and circles
        with self.voiceover(text="Now let's see the same pattern as a cycle - a continuous loop.") as tracker:
            title = Text("The Cycle View", font_size=42)
            self.play(Write(title))
            self.wait(1)
            self.play(FadeOut(title))

            # Create circles
            circles = create_cycle_view("bd*4, ~ sn ~ sn, hh*8")
            self.play(Create(circles))
            self.wait(tracker.duration)

        # [5-12s] Add dots
        # ... (implementation continues)

        # [12-22s] Rotating playhead
        # ... with audio sync
```

---

## Audio Integration Strategy

### Voiceover Tracks
- 4 segments, total ~25 seconds

### Pattern Audio
- Same `pattern_reference.mp3` from Linear view
- Plays during rotation (12-22s)
- Sync rotation to audio beat

### Timing Precision
- One rotation = 1 cycle = (1/CPS) seconds
- At 0.9 CPS: rotation takes ~1.11 seconds
- Time multiple rotations to fit duration

---

## Dependencies

- **Extends**: `lesson01_cycle_clock.py` (CycleClock)
- **Reuses**: Circular visualization concept
- **Adds**: Multi-layer concentric circles

---

## Integration Notes

### Lesson Placement
- **After**: Linear timeline view
- **Creates**: "Different views, same pattern" insight

### MDX Integration
```mdx
The same pattern can be visualized as a circle:

<VideoPlayer
  src="/anim/videos/reference_circular.mp4"
  caption="Circular view showing the looping nature of cycles"
/>

Both views show the exact same pattern - just different perspectives!
```

---

## Testing Checklist

- [ ] Dots positioned correctly on circles
- [ ] Playhead rotation is smooth
- [ ] Rotation speed matches audio
- [ ] Multiple rotations look natural
- [ ] Audio and visual sync
- [ ] All elements visible and clear
- [ ] Duration is 30-35s

---

## Notes for Implementation

- Start with static circles and dots
- Add rotation second
- Audio sync can be approximate for PoC
- Test with single rotation first
- Optimize rendering speed
