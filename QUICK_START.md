# Quick Start Guide - Music Course Platform

**For Developers & Contributors**

---

## 🚀 Getting Started (5 minutes)

### Prerequisites
```bash
# Required
- Node.js 18+ (for Astro frontend)
- npm or yarn
- Git

# Optional (for animations)
- Python 3.10+
- Manim Community Edition
- FFmpeg
```

### Setup

```bash
# 1. Clone and install
cd /path/to/music-course
npm install

# 2. Start development server
npm run dev
# → http://localhost:4321

# 3. Build for production
npm run build
# → dist/ folder
```

---

## 📁 Project Structure

```
music-course/
├── src/
│   ├── pages/              # Lesson content (MDX)
│   │   ├── index.astro     # Landing page
│   │   ├── lesson-01-groove.mdx
│   │   ├── lesson-02-melody.mdx
│   │   └── lesson-03-harmony.mdx
│   ├── layouts/
│   │   └── LessonLayout.astro  # Lesson template
│   └── components/
│       ├── MiniRepl.jsx    # Interactive Strudel REPL
│       └── Box.jsx         # Info boxes
├── anim/                   # Animation system
│   ├── specs/              # Animation specifications
│   ├── video_dsl/          # DSL runtime
│   └── docs/               # Animation docs
├── public/
│   └── anim/videos/        # Rendered animations
└── dist/                   # Build output
```

---

## 📝 Working with Lessons

### Adding Content to a Lesson

Edit `src/pages/lesson-XX-name.mdx`:

```mdx
---
title: Lesson XX · Topic
layout: ../layouts/LessonLayout.astro
---

import { MiniRepl } from '../components/MiniRepl';
import { Box } from '../components/Box';

# Lesson XX · Topic

## Step 1: Concept

<MiniRepl
  client:visible
  tune={`s("bd*4")`}
/>

**Try it:**
Click play and listen!

<Box>
**Experiment:**
- Try changing `4` to `8`
- Try `s("hh*16")`
</Box>
```

### Testing Changes

```bash
# Development mode (hot reload)
npm run dev

# Build and preview
npm run build
npm run preview
```

---

## 🎨 Working with Animations

### Creating a New Animation

1. **Design the concept** (see `anim/LESSON02_03_VISUAL_DESIGN.md`)

2. **Create a spec file**:
   ```bash
   cd anim/specs
   cp lesson02_pitch_intro.py lesson02_new_concept.py
   ```

3. **Edit the spec**:
   ```python
   from video_dsl import Video, Scene, Audio, Write, FadeIn
   from video_dsl.components import PianoRoll, CodeBlock

   video = Video(
       title="Lesson 02 · New Concept",
       duration=30,
       pattern="",
       audio=Audio(pattern_file=None, voiceover_service="gtts"),
   )

   video.scenes = [
       Scene(
           name="intro",
           duration=10,
           voiceover="Your narration here",
           visuals=[
               Write(
                   target=CodeBlock(code='note("0 2 4")'),
                   duration=2.0
               ),
               # ... more visuals
           ]
       )
   ]

   class Lesson02NewConceptScene(DeclarativeScene):
       video = video
   ```

4. **Render the animation**:
   ```bash
   cd anim
   python -m video_dsl.cli specs/lesson02_new_concept.py \
       --render --media-dir ../public/anim --use-wrapper -q l
   ```

5. **Embed in lesson**:
   ```mdx
   <video controls width="100%">
     <source src="/anim/videos/lesson02_new_concept/video.mp4" type="video/mp4" />
   </video>
   ```

### Available Components

See `anim/LESSON02_COMPONENT_REFERENCE.md` for full details.

**Lesson 02 Components**:
- `PianoRoll` - Note visualization
- `NoteNumberLine` - Pitch ruler
- `ScaleGrid` - Scale filtering
- `WaveformAutomation` - Signal curves
- `CodeBlock` - Code display

**Lesson 01 Components** (existing):
- `LinearTimeline` - DAW-style timeline
- `CircularReferenceView` - Circular cycle
- `CycleClockFace` - Clock visualization
- `BeatStrip` - Beat markers
- Many more...

---

## 🧪 Testing

### Frontend Tests
```bash
# Syntax check
npm run build

# Type check (if using TypeScript)
npm run check
```

### Animation Tests
```bash
cd anim

# Syntax validation
python3 -m py_compile video_dsl/components.py
python3 -m py_compile specs/lesson02_pitch_intro.py

# Test import
python3 -c "from video_dsl.components import PianoRoll; print('✓ OK')"
```

---

## 📚 Documentation

### For Content Authors
- `PROGRESS_REPORT.md` - Current status and metrics
- `ROADMAP.md` - Timeline and milestones
- Lesson MDX files - See inline examples

### For Animation Creators
- `anim/LESSON02_03_VISUAL_DESIGN.md` - Design philosophy
- `anim/LESSON02_COMPONENT_REFERENCE.md` - Component usage
- `anim/LESSON02_IMPLEMENTATION_SUMMARY.md` - Technical details
- `anim/IMPLEMENTATION_GUIDE.md` - Original guide

### For Developers
- Component source: `anim/video_dsl/components.py`
- DSL runtime: `anim/video_dsl/runtime.py`
- Models: `anim/video_dsl/models.py`

---

## 🐛 Troubleshooting

### "Module not found" errors
```bash
# Reinstall dependencies
rm -rf node_modules package-lock.json
npm install
```

### Animation import errors
```bash
cd anim
# Make sure you're in the right directory
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
```

### MiniRepl not loading
- Check browser console for errors
- Ensure Strudel dependencies are installed
- Try clearing browser cache

### Videos not showing
- Check path: `/anim/videos/lesson_name/video.mp4`
- Verify file exists in `public/anim/videos/`
- Check browser network tab for 404s

---

## 💡 Tips & Best Practices

### Content Writing
- ✅ Use progressive complexity (simple → complex)
- ✅ Provide "Try it" prompts for every example
- ✅ Include "What's happening?" explanations
- ✅ Add experiment boxes for exploration
- ✅ Use real-world analogies
- ❌ Don't assume prior knowledge
- ❌ Don't skip steps in reasoning

### Animation Design
- ✅ Keep scenes short (5-15s each)
- ✅ One concept per animation
- ✅ Show transformation, not just states
- ✅ Use consistent colors (blue=bass, green=harmony, etc.)
- ✅ Sync visuals to audio
- ❌ Don't overcrowd the screen
- ❌ Don't use jarring transitions

### Code Examples
- ✅ Start with working code
- ✅ Comment complex parts
- ✅ Keep examples under 10 lines when possible
- ✅ Build on previous examples
- ✅ Show one concept at a time
- ❌ Don't introduce multiple new concepts at once
- ❌ Don't use unexplained functions

---

## 🤝 Contributing

### Workflow
1. Check `PROGRESS_REPORT.md` for current priorities
2. Pick a task or suggest a new one
3. Make changes in a feature branch
4. Test thoroughly (content + animations)
5. Submit with documentation updates

### Content Contributions
- New lessons follow existing structure
- Interactive examples required
- Visual analogies encouraged
- Get feedback before finalizing

### Animation Contributions
- Follow design doc (`LESSON02_03_VISUAL_DESIGN.md`)
- Use existing components when possible
- Document new components
- Provide usage examples

---

## 📞 Getting Help

### Documentation
- Start with `PROGRESS_REPORT.md` for overview
- Check `ROADMAP.md` for timeline
- See component references for specifics

### Common Issues
- Animation rendering: Check Manim installation
- Frontend build: Check Node version (18+)
- Import errors: Check PYTHONPATH

### File an Issue
Include:
- What you tried
- Expected vs actual result
- Error messages
- Environment details

---

## 🎯 Current Priorities (Dec 27, 2025)

1. **Test render animations** (highest priority)
2. **Complete Lesson 02 animations** (3 remaining)
3. **Create Lesson 03 animations** (8 total)
4. **User testing preparation**

See `ROADMAP.md` for full timeline.

---

## ✅ Checklist for New Developers

- [ ] Clone repo and run `npm install`
- [ ] Start dev server: `npm run dev`
- [ ] Read `PROGRESS_REPORT.md`
- [ ] Try editing a lesson MDX file
- [ ] Read animation documentation
- [ ] Try creating a simple animation spec
- [ ] Review existing components
- [ ] Check roadmap for priorities

---

**Welcome to the team!** 🎉

Questions? Check the docs above or reach out.

**Last Updated**: December 27, 2025
