# GitHub Copilot Instructions & Prompts

This directory contains reusable instructions and prompts that help GitHub Copilot assist with creating high-quality music course content.

## 📚 Quick Navigation

- **[Quick Reference](QUICK_REFERENCE.md)** - Commands and common tasks
- **[Setup Summary](SETUP_SUMMARY.md)** - What this system does and how to use it
- **[Architecture](ARCHITECTURE.md)** - Visual diagrams of the system
- **Full Documentation** - You're reading it!

## 📁 Structure

```
.github/
├── copilot-instructions.md          # Main instructions file
├── instructions/                    # Detailed guidelines
│   ├── lesson-content.instructions.md
│   ├── animation-creation.instructions.md
│   └── youtube-content.instructions.md
└── prompts/                         # Reusable agent prompts
    ├── create-lesson.prompt.md
    ├── create-animation.prompt.md
    ├── review-lesson.prompt.md
    └── prepare-youtube.prompt.md
```

## 🎯 How It Works

### Instructions Files

Instructions are automatically applied when working on matching files:

| File | Applies To | Purpose |
|------|------------|---------|
| `lesson-content.instructions.md` | `src/pages/lesson-*.mdx` | Guidelines for writing lesson content |
| `animation-creation.instructions.md` | `anim/lesson*.py` | Best practices for Manim animations |
| `youtube-content.instructions.md` | All content | Preparing lessons for video production |

GitHub Copilot automatically follows these guidelines when you're editing relevant files.

### Prompt Files

Prompts are **custom agents** you can invoke in Copilot Chat for specific tasks:

| Prompt | Command | Purpose |
|--------|---------|---------|
| `create-lesson.prompt.md` | `#file:create-lesson` | Guide through creating a new lesson |
| `create-animation.prompt.md` | `#file:create-animation` | Help create educational animations |
| `review-lesson.prompt.md` | `#file:review-lesson` | Comprehensive lesson quality review |
| `prepare-youtube.prompt.md` | `#file:prepare-youtube` | Prepare content for YouTube production |

## 🚀 Usage Examples

### Creating a New Lesson

In Copilot Chat:
```
#file:create-lesson Create Lesson 04 about rhythm patterns and polyrhythms
```

This will guide you through:
- Planning lesson structure
- Writing beginner-friendly content
- Creating progressive code examples
- Identifying animation needs
- Ensuring technical accuracy

### Creating an Animation

In Copilot Chat:
```
#file:create-animation Create animation showing polyrhythm visualization for Lesson 04
```

This will help you:
- Design the visual approach
- Choose appropriate metaphors
- Write clean Manim code
- Test at multiple qualities
- Integrate into lesson

### Reviewing a Lesson

In Copilot Chat:
```
#file:review-lesson Review src/pages/lesson-03-harmony.mdx
```

This provides:
- Comprehensive quality assessment
- Technical accuracy check
- Beginner-friendliness evaluation
- Specific improvement suggestions
- Priority-ranked action items

### Preparing for YouTube

In Copilot Chat:
```
#file:prepare-youtube Prepare lesson 02 for YouTube video production
```

This helps with:
- Script adaptation from MDX
- Visual planning and layouts
- Metadata creation (title, description, tags)
- Production asset checklist
- Engagement strategy

## 📝 Content Standards

All content follows these principles:

### For Lessons (MDX)
- **Beginner-first**: No assumed knowledge
- **Interactive**: Code examples with experimentation
- **Visual**: Animations for abstract concepts
- **Progressive**: Builds complexity gradually
- **Encouraging**: Positive, supportive tone

### For Animations (Python)
- **Educational**: Clarity over flash
- **Accessible**: Color + shape + labels
- **Timed right**: 30-90 seconds per scene
- **Consistent**: Reuse visual metaphors
- **Documented**: Complete docstrings

### For YouTube
- **Engaging**: Hook in first 30 seconds
- **Structured**: Clear chapters/timestamps
- **Accessible**: Captions and high contrast
- **Optimized**: Metadata for discoverability
- **Interactive**: CTAs and engagement prompts

## 🎨 Visual Standards

### Color Coding (Consistent Across All Content)

```python
CYCLE_COLOR = BLUE       # Cycles, time loops
BEAT_COLOR = YELLOW      # Beats, subdivisions
EVENT_COLOR = RED        # Sound events, triggers
LAYER_COLOR = GREEN      # Stacking, combining
EFFECT_COLOR = PURPLE    # Audio effects
HIGHLIGHT_COLOR = ORANGE # Emphasis, attention
```

### Typography

- **Code**: 18-24pt, monospace, high contrast
- **Titles**: 48pt, bold
- **Body**: 32pt
- **Labels**: 24pt minimum

## 🔄 Workflow

### 1. Create Lesson Content
```
#file:create-lesson → Write MDX → Identify animation needs
```

### 2. Create Animations
```
#file:create-animation → Develop Manim scenes → Render → Integrate
```

### 3. Review Quality
```
#file:review-lesson → Get feedback → Revise → Re-review
```

### 4. Prepare for YouTube
```
#file:prepare-youtube → Script → Record → Edit → Publish
```

## 🛠️ Maintenance

### Updating Instructions

When project standards evolve:

1. **Update instruction files** in `.github/instructions/`
2. **Test with Copilot** on relevant files
3. **Update this README** if workflow changes
4. **Notify team** of changes

### Adding New Prompts

To add a new reusable agent:

1. Create `.prompt.md` file in `.github/prompts/`
2. Include frontmatter:
   ```yaml
   ---
   description: Brief description
   argument-hint: What arguments to provide
   tools: ['search', 'problems', 'todos']
   ---
   ```
3. Write step-by-step task instructions
4. Update this README with usage example

## 📚 Resources

- **Strudel Documentation**: https://strudel.cc
- **Manim Documentation**: https://docs.manim.community
- **VS Code Copilot Docs**: https://code.visualstudio.com/docs/copilot

## 💡 Tips

### For Best Results

1. **Be specific**: Provide lesson number, concept, context
2. **Use prompts**: They're designed for comprehensive guidance
3. **Review suggestions**: Copilot helps, but you're the expert
4. **Test everything**: Code, animations, and workflows
5. **Iterate**: Use review prompt to improve drafts

### Common Tasks

**Start a new lesson:**
```
#file:create-lesson Create Lesson 05 about advanced effects and sound design
```

**Fix a complex animation:**
```
@workspace How can I improve the timing in lesson03_chord_visualization.py
to make it easier for beginners to follow?
```

**Optimize for YouTube:**
```
#file:prepare-youtube Prepare lesson 04, focusing on mobile readability
```

**Quick quality check:**
```
#file:review-lesson Quick review of lesson-05-effects.mdx focusing on
code examples and beginner-friendliness
```

## 🤝 Contributing

When creating content:

1. **Follow the instructions** - They ensure consistency
2. **Use the prompts** - They guide through best practices
3. **Test your work** - Code must run, animations must render
4. **Think beginners** - Always explain, never assume
5. **Stay encouraging** - We're building confidence, not just skills

## 🎓 Philosophy

This system embodies our teaching philosophy:

- **Accessible**: No barriers to entry
- **Visual**: Show, don't just tell
- **Interactive**: Learn by doing
- **Encouraging**: Celebrate every win
- **Comprehensive**: From idea to YouTube

The instructions and prompts ensure every piece of content upholds these values.

---

**Questions?** These tools are here to help! Use them freely and iterate toward excellence.
