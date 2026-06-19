# 🚀 Quick Reference Card

## Custom Agents (Prompts)

Use these in Copilot Chat with `#file:` prefix:

### 📝 Create New Lesson
```
#file:create-lesson Create Lesson [XX] about [topic]
```
**What it does**: Guides through writing a complete lesson MDX with code examples, animations, and experimentation challenges.

### 🎬 Create Animation
```
#file:create-animation Create animation for [concept] in Lesson [XX]
```
**What it does**: Helps design and code Manim animations that visualize music concepts for beginners.

### ✅ Review Lesson Quality
```
#file:review-lesson Review [lesson-file.mdx]
```
**What it does**: Comprehensive quality check for technical accuracy, beginner-friendliness, and guidelines adherence.

### 🎥 Prepare for YouTube
```
#file:prepare-youtube Prepare Lesson [XX] for YouTube
```
**What it does**: Script adaptation, metadata creation, visual planning, and production checklist.

---

## Auto-Applied Instructions

These guidelines apply automatically when editing:

| File Pattern | Guideline |
|--------------|-----------|
| `lesson-*.mdx` | Lesson content standards |
| `lesson*.py` | Animation creation standards |
| All files | YouTube preparation guidance |

---

## Color Palette

Use consistently across lessons and animations:

```
🔵 BLUE   - Cycles, time loops
🟡 YELLOW - Beats, subdivisions
🔴 RED    - Sound events, triggers
🟢 GREEN  - Layering, combining
🟣 PURPLE - Audio effects
🟠 ORANGE - Emphasis, highlights
```

---

## Typical Workflow

1️⃣ **Create lesson** → `#file:create-lesson`
2️⃣ **Create animations** → `#file:create-animation` (per concept)
3️⃣ **Review quality** → `#file:review-lesson`
4️⃣ **Prepare video** → `#file:prepare-youtube`

---

## File Locations

```
src/pages/lesson-XX-topic.mdx        ← Lesson content
anim/lessonXX_concept.py             ← Animation source
public/anim/videos/lessonXX_*.mp4    ← Rendered animations
```

---

## Quick Commands

### Render Animation
```bash
# Test (480p)
manim -ql anim/lesson01_cycle.py SceneName

# Production (720p)
manim -qm anim/lesson01_cycle.py SceneName

# YouTube (1080p60)
manim -qh --fps 60 anim/lesson01_cycle.py SceneName
```

### Test Lesson Locally
```bash
npm run dev
# Open http://localhost:4321/lesson-XX-topic
```

---

## Remember

✅ **Target audience**: Complete beginners
✅ **One concept** per section/animation
✅ **Test all code** in Strudel REPL
✅ **30-90 seconds** per animation
✅ **Be encouraging** and supportive

❌ No unexplained jargon
❌ No untested code
❌ No missing animations
❌ No condescending tone

---

**Need help?** Ask Copilot with context:
```
@workspace How do I [specific task]?
```
