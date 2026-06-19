# 🎯 System Architecture

## Overview

```
┌─────────────────────────────────────────────────────────────┐
│                   GitHub Copilot Engine                      │
│  (Automatically applies guidelines based on file context)    │
└──────────────────┬──────────────────────────────────────────┘
                   │
       ┌───────────┴───────────┐
       │                       │
       ▼                       ▼
┌─────────────┐        ┌──────────────┐
│ Instructions│        │   Prompts    │
│ (Auto-Apply)│        │  (On-Demand) │
└─────────────┘        └──────────────┘
       │                       │
       │                       │
       ▼                       ▼
```

## File Type → Guideline Mapping

```
src/pages/lesson-*.mdx
       │
       ├──→ lesson-content.instructions.md
       │    • Beginner-friendly writing
       │    • Progressive code examples
       │    • Animation integration
       │    • Experimentation challenges
       │
anim/lesson*.py
       │
       ├──→ animation-creation.instructions.md
       │    • Visual design principles
       │    • Manim best practices
       │    • Timing and pacing
       │    • Color consistency
       │
All content files
       │
       └──→ youtube-content.instructions.md
            • Script adaptation
            • Visual planning
            • Metadata creation
            • Production workflow
```

## Custom Agent Flow

```
User in Copilot Chat
       │
       ├──→ #file:create-lesson
       │         └──→ create-lesson.prompt.md
       │              • Plan structure
       │              • Write content
       │              • Validate code
       │              • Identify animations
       │
       ├──→ #file:create-animation
       │         └──→ create-animation.prompt.md
       │              • Design visuals
       │              • Write Manim code
       │              • Test renders
       │              • Integrate with lesson
       │
       ├──→ #file:review-lesson
       │         └──→ review-lesson.prompt.md
       │              • Check structure
       │              • Verify accuracy
       │              • Assess beginner-friendliness
       │              • Provide feedback
       │
       └──→ #file:prepare-youtube
                 └──→ prepare-youtube.prompt.md
                      • Adapt script
                      • Plan visuals
                      • Create metadata
                      • Production checklist
```

## Content Creation Pipeline

```
┌──────────────┐
│ Idea/Concept │
└──────┬───────┘
       │
       ▼
┌──────────────────────┐
│ #file:create-lesson  │  ◄── Guided by create-lesson.prompt.md
└──────┬───────────────┘
       │
       ▼
┌─────────────────────────┐
│ Write lesson-XX.mdx     │  ◄── Auto-applies lesson-content.instructions.md
└──────┬──────────────────┘
       │
       ├──→ Identify animations needed
       │
       ▼
┌─────────────────────────────┐
│ #file:create-animation      │  ◄── Guided by create-animation.prompt.md
└──────┬────────────────────────┘
       │
       ▼
┌─────────────────────────────┐
│ Write lessonXX_concept.py   │  ◄── Auto-applies animation-creation.instructions.md
└──────┬────────────────────────┘
       │
       ▼
┌─────────────────────────────┐
│ Render animation            │
│ manim -qm lesson*.py Scene  │
└──────┬────────────────────────┘
       │
       ▼
┌─────────────────────────────┐
│ Integrate into lesson       │
│ <VideoPlayer src="..." />   │
└──────┬────────────────────────┘
       │
       ▼
┌─────────────────────────────┐
│ #file:review-lesson         │  ◄── Guided by review-lesson.prompt.md
└──────┬────────────────────────┘
       │
       ▼
┌─────────────────────────────┐
│ Revise based on feedback    │
└──────┬────────────────────────┘
       │
       ▼
┌─────────────────────────────┐
│ #file:prepare-youtube       │  ◄── Guided by prepare-youtube.prompt.md
│                             │  ◄── Informed by youtube-content.instructions.md
└──────┬────────────────────────┘
       │
       ▼
┌─────────────────────────────┐
│ Record, edit, publish       │
└─────────────────────────────┘
```

## Data Flow

```
┌─────────────────────────────────────────────┐
│ Source Files                                │
├─────────────────────────────────────────────┤
│                                             │
│  .github/                                   │
│  ├── copilot-instructions.md  ◄────┐       │
│  │                                  │       │
│  ├── instructions/                 │       │
│  │   ├── lesson-content.inst...    │       │
│  │   ├── animation-creation...     │       │
│  │   └── youtube-content.inst..    │       │
│  │                                  │       │
│  └── prompts/                       │       │
│      ├── create-lesson.prompt       │       │
│      ├── create-animation.prompt    │       │
│      ├── review-lesson.prompt       │       │
│      └── prepare-youtube.prompt     │       │
│                                     │       │
└─────────────────────────────────────┼───────┘
                                      │
                    ┌─────────────────┘
                    │
                    ▼
         ┌──────────────────────┐
         │  GitHub Copilot      │
         │  Processes & Applies │
         └──────────┬───────────┘
                    │
        ┌───────────┴───────────┐
        │                       │
        ▼                       ▼
┌──────────────┐        ┌──────────────┐
│   Context    │        │  Guidance    │
│  Awareness   │        │  Generation  │
└──────┬───────┘        └──────┬───────┘
       │                       │
       └───────────┬───────────┘
                   │
                   ▼
         ┌─────────────────┐
         │  Target Files   │
         ├─────────────────┤
         │ lesson-XX.mdx   │
         │ lessonXX_*.py   │
         │ README.md       │
         │ etc.            │
         └─────────────────┘
```

## Interaction Model

### Automatic (Instructions)

```
Developer edits file
       │
       ▼
Copilot detects file pattern
       │
       ▼
Applies matching instructions
       │
       ▼
Provides context-aware suggestions
       │
       ▼
Developer accepts/modifies
```

### On-Demand (Prompts)

```
Developer invokes prompt
       │
       ▼
#file:prompt-name [arguments]
       │
       ▼
Copilot loads prompt template
       │
       ▼
Executes step-by-step guidance
       │
       ▼
Provides comprehensive assistance
       │
       ▼
Developer follows guidance
```

## Information Hierarchy

```
copilot-instructions.md
       │
       │ (References)
       │
       ├──→ instructions/
       │    │
       │    ├──→ lesson-content.instructions.md
       │    │    └──→ Detailed writing guidelines
       │    │
       │    ├──→ animation-creation.instructions.md
       │    │    └──→ Manim best practices
       │    │
       │    └──→ youtube-content.instructions.md
       │         └──→ Video production guide
       │
       └──→ prompts/
            │
            ├──→ create-lesson.prompt.md
            │    └──→ Lesson creation workflow
            │
            ├──→ create-animation.prompt.md
            │    └──→ Animation creation workflow
            │
            ├──→ review-lesson.prompt.md
            │    └──→ Quality review process
            │
            └──→ prepare-youtube.prompt.md
                 └──→ Video production workflow
```

## Standards Enforcement

```
┌─────────────────────────────────────┐
│         Content Standards           │
├─────────────────────────────────────┤
│                                     │
│  Beginner-First                     │
│  • No assumed knowledge             │
│  • Defined terminology              │
│  • Encouraging tone                 │
│                                     │
│  Visual Learning                    │
│  • Animations for concepts          │
│  • Progressive examples             │
│  • Color-coded consistently         │
│                                     │
│  Interactive                        │
│  • Runnable code                    │
│  • Experimentation challenges       │
│  • Hands-on practice                │
│                                     │
│  Technical Accuracy                 │
│  • Tested code                      │
│  • Valid syntax                     │
│  • Current API                      │
│                                     │
└─────────────────────────────────────┘
           │
           │ Enforced by
           │
           ▼
┌─────────────────────────────────────┐
│   Instruction Files                 │
│   • Auto-applied on edit            │
│   • Context-aware suggestions       │
│   • Consistent standards            │
└─────────────────────────────────────┘
           │
           │ Validated by
           │
           ▼
┌─────────────────────────────────────┐
│   Review Prompt                     │
│   • #file:review-lesson             │
│   • Comprehensive checks            │
│   • Actionable feedback             │
└─────────────────────────────────────┘
```

## Color System

```
Consistent Across All Content
─────────────────────────────

🔵 BLUE (Cycles)
   • Used in: Cycle visualizations
   • Represents: Time loops, cyclic patterns
   • Files: All lessons and animations

🟡 YELLOW (Beats)
   • Used in: Beat markers, subdivisions
   • Represents: Timing, rhythm structure
   • Files: Rhythm-focused content

🔴 RED (Events)
   • Used in: Sound triggers, events
   • Represents: Actions, occurrences
   • Files: Pattern visualizations

🟢 GREEN (Layers)
   • Used in: Stacking, combining
   • Represents: Composition, synthesis
   • Files: Stack/layer tutorials

🟣 PURPLE (Effects)
   • Used in: Audio effects
   • Represents: Processing, transformation
   • Files: Effect demonstrations

🟠 ORANGE (Highlight)
   • Used in: Emphasis, attention
   • Represents: Focus, importance
   • Files: All content for emphasis
```

## Quality Gates

```
Creation → Testing → Review → Publication

┌────────────┐
│  Create    │  ◄── Instructions auto-apply
│  Content   │  ◄── Prompts guide process
└─────┬──────┘
      │
      ▼
┌────────────┐
│   Test     │  • Code runs in Strudel
│  Locally   │  • Animations render
└─────┬──────┘  • Links work
      │
      ▼
┌────────────┐
│   Review   │  #file:review-lesson
│  Quality   │  • Structure check
└─────┬──────┘  • Accuracy validation
      │         • Style consistency
      ▼
┌────────────┐
│  Prepare   │  #file:prepare-youtube
│   Video    │  • Script adaptation
└─────┬──────┘  • Metadata creation
      │         • Asset preparation
      ▼
┌────────────┐
│  Publish   │  • Upload to YouTube
│  & Share   │  • Cross-promote
└────────────┘  • Monitor engagement
```

---

This architecture ensures **consistent quality**, **scalable processes**, and **efficient workflows** for creating beginner-friendly music education content.
