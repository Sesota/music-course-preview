# Visual Mockup: Beating Demo Animation

**Scene-by-Scene Visual Layout**

---

## Scene 1: Intro (5 seconds)

```
┌─────────────────────────────────────────────────────────────┐
│                                                             │
│                                                             │
│                                                             │
│                  Pure vs. Equal Temperament                 │
│                    (Blue, size 48, centered)                │
│                                                             │
│                  Why Perfect Tuning Is Impossible           │
│                  (Gray, size 28, below title)               │
│                                                             │
│                                                             │
│                                                             │
└─────────────────────────────────────────────────────────────┘

Voiceover: "What happens when we stack perfect intervals?"
Animation: Title writes in, subtitle fades in, brief hold, fade out
```

---

## Scene 2: Pure Fifth Demo (10 seconds)

```
┌─────────────────────────────────────────────────────────────┐
│  Pure Fifth: 3/2 Ratio                (Orange, size 32)    │
│  440 Hz + 660 Hz                       (Gray, size 24)      │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ╭─────────────────────────────────────────────────╮       │
│  │ ∿∿∿∿∿∿∿∿∿∿∿∿∿∿∿∿∿∿∿∿∿∿∿∿∿∿∿∿∿∿∿∿∿∿∿∿∿∿∿∿∿∿∿∿∿ │       │
│  │                                                 │       │
│  │ Base: 440 Hz (Blue)                             │       │
│  ╰─────────────────────────────────────────────────╯       │
│                                                             │
│  ╭─────────────────────────────────────────────────╮       │
│  │ ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~     │       │
│  │                                                 │       │
│  │ Fifth: 660 Hz (Orange)                          │       │
│  ╰─────────────────────────────────────────────────╯       │
│                                                             │
│  ╭─────────────────────────────────────────────────╮       │
│  │ ∿∿∿~~~∿∿∿~~~∿∿∿~~~∿∿∿~~~∿∿∿~~~∿∿∿~~~∿∿∿~~~∿∿∿ │       │
│  │                                                 │       │
│  │ Combined: Stable (Yellow)                       │       │
│  ╰─────────────────────────────────────────────────╯       │
│                                                             │
│  ✓ No Beating - Waves Align Perfectly (Green text)         │
│                                                             │
└─────────────────────────────────────────────────────────────┘

Voiceover: "A pure fifth uses a 3-to-2 frequency ratio.
            When combined, the waves align perfectly—no beating."
            
Animation:
  1. Base wave draws in (blue sine, 440 Hz)
  2. Fifth wave draws in (orange sine, 660 Hz)
  3. Combined wave appears below (yellow)
  4. Green checkmark appears
  5. Play audio: steady tone, no wavering
```

---

## Scene 3: Equal Tempered Fifth Demo (10 seconds)

```
┌─────────────────────────────────────────────────────────────┐
│  Equal Tempered Fifth: 2^(7/12) ≈ 1.4983  (Orange, size 32)│
│  440 Hz + 659.255 Hz (slightly flat)  (Gray, size 24)      │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ╭─────────────────────────────────────────────────╮       │
│  │ ∿∿∿∿∿∿∿∿∿∿∿∿∿∿∿∿∿∿∿∿∿∿∿∿∿∿∿∿∿∿∿∿∿∿∿∿∿∿∿∿∿∿∿∿∿ │       │
│  │                                                 │       │
│  │ Base: 440 Hz (Blue)                             │       │
│  ╰─────────────────────────────────────────────────╯       │
│                                                             │
│  ╭─────────────────────────────────────────────────╮       │
│  │ ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~     │       │
│  │                                                 │       │
│  │ Fifth: 659.255 Hz (Orange, slightly dimmer)     │       │
│  ╰─────────────────────────────────────────────────╯       │
│                                                             │
│  ╭─────────────────────────────────────────────────╮       │
│  │ ∿∿∿~~~∿∿∿~~~∿∿∿~__~∿∿∿~~~∿∿∿~~~∿∿∿~~~∿∿∿~__~ │       │
│  │              ↑ Amplitude dip (Red marker)       │       │
│  │ Combined: Beating Visible (Yellow)              │       │
│  ╰─────────────────────────────────────────────────╯       │
│                                                             │
│  ⚠ Beating Detected - Slight Detuning (Red text)           │
│     Difference: 0.745 Hz                                   │
│                                                             │
└─────────────────────────────────────────────────────────────┘

Voiceover: "An equal tempered fifth is slightly flat—off by about 2 cents.
            Now watch: the combined waveform shows beating—
            that wavering amplitude tells us it's not perfectly in tune."

Animation:
  1. Base wave draws in (same as before)
  2. Fifth wave draws in (659.255 Hz, slightly darker orange)
  3. Combined wave shows amplitude modulation (beating)
  4. Red arrows highlight the "dips" in amplitude
  5. Warning symbol + text appears
  6. Play audio: wavering tone, beating audible
```

---

## Scene 4: Side-by-Side Comparison (10 seconds)

```
┌─────────────────────────────────────────────────────────────┐
│                      Comparison                             │
│                   (White, size 40, centered)                │
├─────────────────────┬───────────────────────────────────────┤
│                     │                                       │
│  Pure Fifth         │  Equal Tempered Fifth                 │
│  (Green label)      │  (Red label)                          │
│                     │                                       │
│  440 + 660 Hz       │  440 + 659.255 Hz                     │
│                     │                                       │
│  ╭────────────────╮ │ ╭────────────────╮                   │
│  │ ∿∿∿~~~∿∿∿~~~∿∿ │ │ │ ∿∿∿~~~∿~__~∿∿∿ │                   │
│  │                │ │ │        ↑ Beat  │                   │
│  │ Stable         │ │ │ Wavering       │                   │
│  ╰────────────────╯ │ ╰────────────────╯                   │
│                     │                                       │
│  ✓ Perfectly aligned│  ⚠ 0.745 Hz beating                  │
│                     │                                       │
│                     │                                       │
│         3/2 = 1.5000     vs.     2^(7/12) ≈ 1.4983         │
│                     │                                       │
└─────────────────────┴───────────────────────────────────────┘

Voiceover: "Side by side: pure on the left stays stable,
            equal tempered on the right wavers.
            This slight mistune is the compromise that lets pianos
            play in all twelve keys."

Animation:
  1. Screen splits vertically with gray divider
  2. Left: pure fifth waveform (from scene 2)
  3. Right: ET fifth waveform (from scene 3)
  4. Red pulsing circles highlight beating on right
  5. Formulas fade in at bottom
  6. Play audio: left channel = stable, right channel = beating
```

---

## Scene 5: Wrap-Up (5 seconds)

```
┌─────────────────────────────────────────────────────────────┐
│                                                             │
│                                                             │
│                                                             │
│        Equal Temperament: The Universal Compromise          │
│               (Orange, size 42, centered)                   │
│                                                             │
│     Every interval slightly wrong, but consistently         │
│     wrong enough to work in all 12 keys                     │
│               (Gray, size 28, centered)                     │
│                                                             │
│                                                             │
│           This is why Strudel uses note(0..12)              │
│             (Blue, size 24, centered, italic)               │
│                                                             │
│                                                             │
└─────────────────────────────────────────────────────────────┘

Voiceover: "Equal temperament: every interval slightly wrong,
            but consistently wrong enough to work everywhere."

Animation: Text fades in line by line, holds, then fades out
```

---

## Technical Implementation Notes

### Waveform Rendering

**NumPy Generation:**
```python
import numpy as np

def generate_sine(freq, duration, sample_rate=44100):
    t = np.linspace(0, duration, int(sample_rate * duration))
    return np.sin(2 * np.pi * freq * t)

# Pure fifth
base = generate_sine(440, 3.0)
pure_fifth = generate_sine(660, 3.0)
pure_combined = base + pure_fifth

# Equal tempered fifth
et_fifth = generate_sine(659.255, 3.0)
et_combined = base + et_fifth
```

**Manim Visualization:**
```python
from manim import Line, VGroup

def create_waveform(audio_data, color, downsample=100):
    """Convert audio array to visual waveform"""
    points = audio_data[::downsample]  # Sample every Nth point
    lines = VGroup()
    for i in range(len(points) - 1):
        x1, y1 = i * 0.1, points[i] * 2
        x2, y2 = (i + 1) * 0.1, points[i + 1] * 2
        line = Line([x1, y1, 0], [x2, y2, 0], color=color, stroke_width=2)
        lines.add(line)
    return lines
```

### Beating Detection

**Highlight Algorithm:**
```python
def detect_beats(audio_data, threshold=0.3):
    """Find amplitude dips (beating points)"""
    envelope = np.abs(audio_data)
    local_min = (envelope < threshold) & (np.roll(envelope, 1) > threshold)
    return np.where(local_min)[0]

# In scene
beat_points = detect_beats(et_combined)
for point in beat_points:
    # Create red indicator at each beating point
    indicator = Circle(radius=0.1, color=RED)
    indicator.move_to([point * scale_factor, waveform_y, 0])
    self.play(FadeIn(indicator), run_time=0.1)
```

### Audio Playback Sync

**Strategy:**
```python
# Render audio to WAV
import scipy.io.wavfile as wavfile
wavfile.write('pure_fifth.wav', 44100, pure_combined.astype(np.int16))
wavfile.write('et_fifth.wav', 44100, et_combined.astype(np.int16))

# In scene
with self.voiceover(text="..."):
    # Waveform animates as audio plays
    self.add_sound('pure_fifth.wav')
    self.play(Create(waveform_viz), run_time=3.0)
```

---

## Color & Style Reference

**Colors (from animation_constants.py):**
- Base frequency: `Colors.CYCLE` (#58C4DD - Blue)
- Fifth frequency: `Colors.HIGHLIGHT` (#FFA500 - Orange)
- Combined waveform: `#FFFF00` (Yellow)
- Stable indicator: `Colors.SUCCESS` (#00FF00 - Green)
- Beating warning: `Colors.ERROR` (#FF0000 - Red)
- Labels: `Colors.NEUTRAL` (#808080 - Gray)

**Typography:**
- Title: 48px, Bold
- Subtitle: 28px, Regular
- Frequency labels: 24px, Monospace
- Annotations: 20px, Italic

**Timing:**
- Fade in/out: 0.5s
- Waveform draw: 1.5-2.0s (synced with audio)
- Hold important moments: 2-3s
- Quick transitions: 0.3s

---

## Acceptance Criteria Checklist

Visual:
- [ ] Waveforms are clearly visible (adequate stroke width, contrast)
- [ ] Beating is OBVIOUS (amplitude modulation visible to naked eye)
- [ ] Split-screen comparison is balanced (equal width, aligned)
- [ ] Labels don't overlap with waveforms
- [ ] Red beating indicators are prominent

Audio:
- [ ] Pure fifth sounds stable (no wavering)
- [ ] ET fifth has audible beating (wavering volume)
- [ ] Difference is CLEAR when heard side-by-side
- [ ] Audio sync is perfect (waveform matches sound)

Pedagogical:
- [ ] Explanation is accessible to complete beginners
- [ ] Math is shown but not overwhelming (formulas at end)
- [ ] "Aha moment" is clear: "compromise that works everywhere"
- [ ] Connects to Strudel context (note(0..12) explanation)

Technical:
- [ ] Renders in <5 minutes at 480p
- [ ] No errors or warnings
- [ ] File size <10MB for web embedding
- [ ] Voiceover is audible and clear

---

## Estimated Render Output

**File Specs:**
- Resolution: 854x480 (480p) for fast iteration
- Frame rate: 15 fps (use `-ql` flag)
- Duration: ~40 seconds
- File size: ~5-8 MB (H.264 compression)
- Render time: ~3-5 minutes on modest hardware

**Final Production:**
- Resolution: 1920x1080 (1080p) with `-qh` flag
- Frame rate: 30 fps
- File size: ~15-20 MB
- Render time: ~10-15 minutes

---

*This mockup provides visual reference for implementation. Actual rendered output may vary based on Manim constraints and artistic adjustments during development.*
