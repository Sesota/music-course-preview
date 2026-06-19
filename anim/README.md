# Lesson 01 Animations

This directory contains Manim animations that visualize music theory concepts from Lesson 01: Pulse & Groove Foundations.

## 🎬 Animation Files

### 1. **Cycle Clock** (`lesson01_cycle_clock.py`)
   - **Scene: `CycleClock`** - Shows what a "cycle" means in Strudel (circular time loop)
   - **Scene: `EventDistribution`** - Demonstrates how events like `"bd*4"` are distributed around the cycle

### 2. **Mini-Notation** (`lesson01_mini_notation.py`)
   - **Scene: `MiniNotationMultiply`** - Explains the `*` operator (e.g., `"bd*4"` = 4 kicks per cycle)
   - **Scene: `MiniNotationRests`** - Shows how `~` creates rests/silences
   - **Scene: `MiniNotationBrackets`** - Demonstrates `[]` grouping for subdivisions

### 3. **Stack Layers** (`lesson01_stack_layers.py`)
   - **Scene: `StackLayers`** - Visualizes how `stack()` combines multiple patterns into a groove

### 4. **Audio Effects** (`lesson01_effects.py`)
   - **Scene: `AudioEffects`** - Explains cutoff filters, distortion, and reverb visually

### 5. **Swing & Tempo** (`lesson01_swing_tempo.py`)
   - **Scene: `SwingTiming`** - Compares straight vs. swung timing
   - **Scene: `TempoVisualization`** - Shows CPS to BPM conversion with animated metronome

## 🚀 Rendering Instructions

### Prerequisites

**Option A: Local Installation**
```bash
# Install system dependencies (Ubuntu/Debian)
sudo apt-get install libcairo2-dev libpango1.0-dev ffmpeg

# Install Manim
pip install manim
```

**Option B: Docker**
```bash
docker pull manimcommunity/manim
```

### Render All Animations

```bash
chmod +x render_animations.sh
./render_animations.sh
```

This will create MP4 files in the `videos/` directory.

### Render Individual Scenes

```bash
# Example: Render the Cycle Clock scene
manim -qm -o cycle_clock.mp4 lesson01_cycle_clock.py CycleClock

# High quality (1080p60)
manim -qh -o cycle_clock_hd.mp4 lesson01_cycle_clock.py CycleClock

# Low quality for testing (480p15)
manim -ql -o cycle_clock_test.mp4 lesson01_cycle_clock.py CycleClock
```

## 📺 Using Animations in Lessons

Once rendered, embed them in MDX files:

```mdx
<video controls width="100%" style="border-radius: 8px; margin: 1rem 0;">
  <source src="/anim/videos/cycle_clock.mp4" type="video/mp4" />
</video>
```

Or use Astro's video component:

```astro
---
import VideoPlayer from '../components/VideoPlayer.astro';
---

<VideoPlayer
  src="/anim/videos/cycle_clock.mp4"
  caption="Understanding cycles in Strudel"
/>
```

## 🎨 Customization

Each animation is designed to be easily modified:

- **Colors**: Change the color constants at the top of each scene
- **Timing**: Adjust `run_time` parameters in `self.play()` calls
- **Content**: Add or remove visual elements as needed
- **Quality**: Use `-qk` for 4K rendering

## 🔧 Troubleshooting

**pycairo build fails:**
```bash
# Make sure you have Cairo development headers
sudo apt-get install libcairo2-dev pkg-config python3-dev
```

**ModuleNotFoundError: No module named 'manim':**
```bash
# Ensure you're in the correct Python environment
source /path/to/venv/bin/activate
pip install manim
```

**Docker permission issues:**
```bash
# Run Docker with proper volume mounts
docker run --rm -v "$(pwd):/manim" manimcommunity/manim \
  -qm -o output.mp4 script.py SceneName
```

## 📚 Resources

- [Manim Documentation](https://docs.manim.community/)
- [3Blue1Brown's Manim](https://github.com/3b1brown/manim)
- [Manim Community Discord](https://discord.gg/mMRrZQW)

## 🎯 Design Philosophy

These animations follow 3Blue1Brown's principles:

1. **Build up gradually** - Start simple, add complexity step-by-step
2. **Use intuitive analogies** - Clocks for cycles, rooms for reverb
3. **Show, don't just tell** - Animate transformations rather than static diagrams
4. **Non-musician friendly** - No assumed music theory knowledge required
5. **Interactive feel** - Playback animations that sync with audio concepts

## 📝 License

These animation scripts are part of the Music Course project and follow the same license terms.
