---
applyTo: 'src/pages/lesson-*.mdx, anim/lesson*.py'
---
# YouTube Content Preparation Instructions

These guidelines ensure that lesson content and animations are optimized for YouTube video production, creating engaging educational content for music theory and creative live-coding.

## Project Vision

Transform interactive lessons into **engaging YouTube tutorials** that teach music theory and Strudel live-coding to beginners. Videos should feel like a friendly mentor guiding viewers through hands-on music creation.

## Target Platform: YouTube

### Audience Expectations

- **Watch time**: 10-20 minutes per lesson video
- **Viewing context**: Mobile, tablet, desktop (optimize for all)
- **Attention span**: Hook viewers in first 30 seconds
- **Engagement**: Encourage likes, comments, and trying the code themselves

### Video Format

- **Resolution**: 1920x1080 (1080p)
- **Aspect ratio**: 16:9
- **Frame rate**: 30 or 60 fps
- **Quality**: High bitrate (export from editing software)

## Content Adaptation Strategy

### From Interactive Lesson → YouTube Script

**The lesson MDX is your script foundation**, but needs adaptation:

1. **Add verbal transitions**: Connect sections smoothly
2. **Explain visual cues**: "As you can see here..." "Notice how..."
3. **Add personality**: Enthusiasm, encouragement, relatable comments
4. **Include CTAs**: "Try this yourself", "Link in description", "Subscribe for next lesson"
5. **Time awareness**: Mention progress ("We're halfway there!", "One more concept...")

### Script Structure Template

```
[0:00-0:30] HOOK & INTRO
- Tease the end result (play the final groove)
- "By the end of this video, you'll create THIS groove"
- Lesson number and title card

[0:30-1:30] WHAT YOU'LL LEARN
- Quick overview (3-5 bullet points)
- Establish no prerequisites needed
- Set expectations: "This is easier than you think!"

[1:30-3:00] CONCEPT 1: FOUNDATION
- Introduce concept with analogy
- Show animation
- Demonstrate in code
- Run and hear result

[3:00-5:00] CONCEPT 2: BUILDING BLOCKS
- Build on previous concept
- Animation → Code → Sound
- Encourage experimentation

[5:00-8:00] CONCEPT 3: PRACTICAL APPLICATION
- Combine concepts
- Build toward final pattern
- Multiple examples

[8:00-10:00] CONCEPT 4: POLISH & EFFECTS
- Add effects or refinements
- Show variations
- Highlight creative possibilities

[10:00-11:00] FINAL RESULT & RECAP
- Play complete groove
- Quick recap of 3-5 key learnings
- Encourage viewer to try it

[11:00-11:30] OUTRO & CTA
- Next lesson tease
- Call to action (subscribe, comment, try it yourself)
- Thank viewers
```

## Video Production Elements

### Visual Layers

**Primary content:**
1. **Code editor** (left 60% of screen)
   - Show actual Strudel REPL or IDE
   - Large, readable font (18-20pt minimum)
   - Syntax highlighting for readability

2. **Animations** (full screen or right 40%)
   - Rendered Manim animations
   - Overlay on code or full-screen takeover
   - Synced with explanation

3. **Output visualization** (bottom strip or corner)
   - Waveform, spectrum analyzer, or beat indicator
   - Shows audio output in real-time

**Secondary elements:**
- **Text overlays**: Key terms, code syntax, reminders
- **Callouts/arrows**: Highlight specific code or visual elements
- **Background music**: Subtle, non-distracting (if any)

### Screen Layout Options

**Option A: Split Screen**
```
+--------------------------------+
|  Code Editor (60%)  | Anim(40%)|
|                     |          |
|                     |          |
|                     |          |
+--------------------------------+
| Output visualization (10%)     |
+--------------------------------+
```

**Option B: Full Takeover**
```
+--------------------------------+
|                                |
|   Animation (Full Screen)      |
|                                |
|                                |
+--------------------------------+
```
Then transition back to code.

**Option C: Picture-in-Picture**
```
+--------------------------------+
|  Code Editor (Full)            |
|                                |
|                 +----------+   |
|                 | Anim PIP |   |
+--------------------------------+
```

## Animation Integration

### Timing Animations with Narration

**Before showing code:**
```
[Narration]: "Before we write any code, let's understand what a cycle is..."
[Visual]: Full-screen animation of cycle clock
[Duration]: Animation length + 2 seconds of silence at end
[Transition]: Fade or wipe to code editor
```

**After showing code:**
```
[Visual]: Code on screen
[Narration]: "Here's what this pattern looks like visually..."
[Visual]: PIP or split-screen animation
[Duration]: Animation plays once
[Transition]: Fade out animation, keep code visible
```

### Animation Export Settings

For YouTube integration, export animations with:

```bash
# High quality, 1080p60
manim -qh --fps 60 -o lesson01_cycle_clock.mp4 lesson01_cycle_clock.py CycleClock

# With transparency (for overlays)
manim -qh --fps 60 --transparent -o cycle_clock_alpha.mov lesson01_cycle_clock.py CycleClock
```

**File format recommendations:**
- **MP4 (H.264)**: Standard, good compression
- **MOV (ProRes)**: Higher quality for editing
- **WebM**: Alternative with alpha channel

### Per-Video Changelog (Required)

- Keep a changelog file for every video asset in `/public/anim/changelogs/`, mirroring the source path from `/public/anim/videos/` and using `.md` or `.mdx`.
- Changelog entries must be iterative and append-only (date + concise bullet list of adjustments).
- Any agent changing a rendered video, timing, visuals, or linked asset must update that video's changelog in the same change set.

## Code Presentation

### Live Coding vs. Pre-Written

**Recommended: Hybrid approach**

1. **Pre-written code** appears line by line (typing effect)
2. **Cursor movement** shows which line is being discussed
3. **Highlighting** emphasizes current concept
4. **Live execution** - actually run the code and hear output

**Tools:**
- Screen recording software (OBS, ScreenFlow, Camtasia)
- Code playback plugins (for typing effect)
- Cursor highlighting tools

### Code Readability

**Font choices:**
```
Good:
- Fira Code (ligatures)
- JetBrains Mono
- Source Code Pro
- Monaco

Size: 18-24pt (test at 1080p)
```

**Color scheme:**
- High contrast (dark theme preferred)
- Syntax highlighting that works on video
- Avoid red/green alone (colorblind friendly)

**Code formatting:**
```javascript
// Good - vertical space, clear structure
s("bd*4")
  .gain(0.8)
  .lpf(800)

// Bad - cramped, hard to follow
s("bd*4").gain(0.8).lpf(800)
```

## Audio Production

### Voiceover Guidelines

**Tone:**
- Enthusiastic but not overwhelming
- Friendly and encouraging
- Clear pronunciation (especially technical terms)
- Moderate pace (not too fast)

**Recording quality:**
- Quiet room (no echo, background noise)
- Good microphone (USB condenser minimum)
- Consistent volume levels
- Remove mouth clicks, breaths (in editing)

**Script reading tips:**
- Mark natural pauses
- Highlight words to emphasize
- Note where to speed up/slow down
- Record in sections (easier to edit)

### Music & Sound Effects

**Background music:**
- Very subtle volume (-20 to -30 dB)
- Instrumental only (no lyrics to compete with narration)
- Matches energy of content
- Creative Commons or royalty-free

**Sound design:**
- Whoosh for transitions
- Click for code appearing
- Success chime for completed pattern
- Error sound for mistakes/corrections (if showing common errors)

**Strudel audio output:**
- Clean recording of patterns being demonstrated
- Adjust volume to be clear but not overwhelming
- Consider fading music out when playing code output

## Engagement Techniques

### Hook Viewers Immediately

**First 10 seconds:**
```
[Visual]: Final groove playing with cool visualization
[Narration]: "In the next 12 minutes, you'll create this groove from scratch -
              no music theory required. Let's go!"
[Visual]: Transition to title card
```

### Maintain Engagement

**Pattern interrupts** (every 2-3 minutes):
- Switch camera angle (if using webcam)
- Full-screen animation
- Quick quiz: "Pause and predict what this code will do"
- Show a surprising variation

**Progress indicators:**
- "We're halfway done building this groove"
- "Just two more concepts to go"
- "Let's add the final polish"

**Celebrate wins:**
- "Nice! That's your first complete pattern!"
- "Already sounding great"
- "You just learned a technique used by professional producers"

### Calls-to-Action (CTAs)

**Throughout video:**
- "Pause here and try changing the numbers"
- "Comment below with what you created"
- "The code is in the description - try it yourself"

**End of video:**
- "If you enjoyed this, hit subscribe for Lesson 02"
- "Share your creations on social with #StrudelMusic"
- "Try the challenges in the description"

## Video Metadata

### Title Format

**Pattern:**
```
Lesson [XX]: [Concept] - [Outcome] | [Series Name]
```

**Examples:**
- `Lesson 01: Pulse & Groove - Create Your First Beat | Strudel Music Course`
- `Lesson 02: Melody Basics - Write Catchy Hooks | Strudel Music Course`

**Best practices:**
- Front-load important words
- Include numbers (people like series)
- Promise an outcome
- Keep under 60 characters

### Description Template

```
🎵 Learn [main concept] in this beginner-friendly Strudel tutorial!

⏱️ TIMESTAMPS
0:00 - Intro & What You'll Learn
1:30 - Understanding [Concept 1]
3:45 - [Concept 2] in Action
6:20 - Building the Complete Pattern
9:50 - Recap & Next Steps

💻 TRY IT YOURSELF
Strudel REPL: https://strudel.cc
Code from this lesson: [link to GitHub/website]

📚 RESOURCES
• Documentation: [link]
• Sample library: [link]
• Discord community: [link]

🎯 IN THIS LESSON
✓ What is a cycle in Strudel
✓ Mini-notation syntax (*, ~, [])
✓ Layering patterns with stack()
✓ Adding audio effects

💡 NO EXPERIENCE REQUIRED
Never coded before? No music theory? No problem! This course starts from zero.

🔔 SUBSCRIBE for Lesson 02: Melody Basics

📝 CHAPTERS
[Use YouTube's chapter feature]

#Strudel #LiveCoding #MusicTheory #BeginnerTutorial
```

### Tags

**Include 10-15 relevant tags:**
- Primary: `Strudel`, `live coding`, `music theory`
- Secondary: `beginner tutorial`, `electronic music`, `coding for musicians`
- Technical: `JavaScript`, `TidalCycles`, `algorithmic composition`
- Audience: `learn music production`, `creative coding`

### Thumbnail Design

**Key elements:**
- **Lesson number**: Large, visible (top-left corner)
- **Key visual**: Main concept illustration (cycle clock, waveform, etc.)
- **Text overlay**: 2-4 words max ("PULSE & GROOVE")
- **Consistent branding**: Same style across all lessons

**Design specs:**
- Size: 1280x720 pixels
- Format: JPG, PNG, or GIF
- File size: Under 2MB
- Aspect ratio: 16:9

**Color psychology:**
- Bright colors stand out in search results
- High contrast between text and background
- Consistent color scheme across series

## Editing Workflow

### Post-Production Checklist

**Video editing:**
- [ ] Cut out long pauses, filler words ("um", "uh")
- [ ] Add intro/outro animations
- [ ] Insert Manim animations at correct timestamps
- [ ] Add text overlays for key terms
- [ ] Color grade for consistency
- [ ] Add cursor highlights/zooms when needed

**Audio editing:**
- [ ] Normalize audio levels
- [ ] Remove background noise
- [ ] Add compression/EQ to voice
- [ ] Mix background music (if using)
- [ ] Sync audio with code execution

**Graphics:**
- [ ] Add title card (0:00)
- [ ] Insert chapter markers
- [ ] Create end screen (last 20 seconds)
- [ ] Add subscribe button animation
- [ ] Include social media handles

### Software Recommendations

**Screen recording:**
- OBS Studio (free, powerful)
- ScreenFlow (Mac, user-friendly)
- Camtasia (Windows/Mac, beginner-friendly)

**Video editing:**
- DaVinci Resolve (free, professional)
- Final Cut Pro (Mac)
- Adobe Premiere Pro (cross-platform, industry standard)

**Animation rendering:**
- Manim Community Edition (free)

**Audio editing:**
- Audacity (free)
- Adobe Audition
- Logic Pro (Mac)

## Lesson-Specific Adaptations

### Lesson 01: Pulse & Groove

**Special considerations:**
- First video - introduce yourself and series
- Explain the Strudel REPL interface
- Show where to access the tool
- Slower pace (establish baseline)

**Key animations:**
- Cycle clock (MUST include)
- Event distribution
- Mini-notation operators

### Lesson 02: Melody

**Special considerations:**
- Build on Lesson 01 concepts
- Quick recap (30 seconds max)
- Introduce pitch/scales visually

**Key animations:**
- Scale visualization
- Pitch relationships
- Melody contour

### Lesson 03+: Advanced Topics

**Special considerations:**
- Assume viewers completed previous lessons
- Quick references to past concepts
- More complex code, slower explanations
- Show variations and creative applications

## Accessibility

### Captions/Subtitles

**Required:**
- Upload .SRT caption file
- Include technical terms, code
- Time captions precisely
- Proofread for accuracy

**YouTube auto-captions are not sufficient** - always review and correct.

### Visual Accessibility

- High contrast in code editor
- Clear text size (readable on mobile)
- Don't rely on color alone
- Describe visual elements verbally

### Cognitive Accessibility

- Clear structure (follow script template)
- One concept at a time
- Frequent recaps
- Pause before transitions

## Publishing Strategy

### Release Schedule

**Consistency is key:**
- Same day of week (e.g., every Monday)
- Same time (best: early morning EST)
- Announce upcoming videos

### Cross-Promotion

**Before launch:**
- Teaser on social media
- Blog post announcement
- Email to subscriber list

**At launch:**
- YouTube community tab post
- Twitter/X thread
- Reddit (r/livecoding, r/algorithmicmusic)
- Discord community

**After launch:**
- Pin comment asking for feedback
- Respond to comments within 24 hours
- Create "playlist" for full course

### Analytics & Iteration

**Monitor YouTube metrics:**
- Watch time (retention rate)
- Click-through rate (thumbnail/title)
- Average view duration
- Likes/comments ratio

**Adapt based on data:**
- If retention drops at 3:00, that section may be too long
- High CTR but low retention = misleading title/thumbnail
- Lots of comments = engagement opportunity

## Legal & Copyright

### Music Licensing

**Strudel output:**
- Samples from Dirt Samples (check license)
- Original patterns are your own

**Background music:**
- Use royalty-free or Creative Commons
- Attribute properly in description
- YouTube Audio Library is safe

### Code Licensing

**Strudel code:**
- Open source (MIT license typically)
- Mention in description
- Link to Strudel project

**Your code examples:**
- Consider releasing as CC0 or MIT
- Encourage remixing and sharing

## Final Checks Before Publishing

### Technical Quality

- [ ] Video renders at 1080p60
- [ ] Audio is clear and balanced
- [ ] No visual glitches or artifacts
- [ ] Animations play smoothly
- [ ] Code is readable on mobile

### Content Quality

- [ ] All code examples work correctly
- [ ] Links in description are valid
- [ ] Captions are accurate
- [ ] Thumbnail is eye-catching
- [ ] Title is compelling and accurate

### Engagement

- [ ] Clear CTA in video and description
- [ ] Pinned comment prepared
- [ ] Community tab post ready
- [ ] Social media posts scheduled

### Branding

- [ ] Consistent intro/outro
- [ ] Series branding visible
- [ ] Subscribe button added
- [ ] End screen links to next lesson/playlist

## Measuring Success

### Key Performance Indicators (KPIs)

**Engagement:**
- Comments per view (target: 1-2%)
- Likes per view (target: 5-10%)
- Shares (bonus metric)

**Growth:**
- Subscriber gain per video
- Playlist watch time
- Returning viewers

**Educational impact:**
- Comments showing understanding
- Viewer projects shared
- Questions about next steps (they want more!)

### Qualitative Feedback

**Good signs:**
- "This finally made it click for me"
- "I made my first beat!"
- "When is the next lesson?"
- Projects shared in comments

**Warning signs:**
- "Too fast, couldn't follow"
- "I don't have the software"
- "What's a cycle?" (after explained)

**Act on feedback:**
- Address common questions in pinned comment
- Create supplementary videos if needed
- Adjust pacing in future lessons

---

## Quick Reference: YouTube Checklist

**Pre-Production:**
- [ ] Script adapted from MDX lesson
- [ ] Animations rendered at 1080p60
- [ ] Code examples tested
- [ ] Timestamps planned

**Production:**
- [ ] Screen recording at 1080p
- [ ] Voiceover recorded
- [ ] Code executed live
- [ ] Animations integrated

**Post-Production:**
- [ ] Video edited and color graded
- [ ] Audio mixed and balanced
- [ ] Graphics added (title, overlays, end screen)
- [ ] Captions created and synced
- [ ] Corresponding per-video changelog entry appended

**Publishing:**
- [ ] Title optimized (under 60 chars)
- [ ] Description complete (links, timestamps, tags)
- [ ] Thumbnail created (1280x720, eye-catching)
- [ ] Tags added (10-15 relevant tags)
- [ ] Captions uploaded
- [ ] End screen configured
- [ ] Added to playlist

**Promotion:**
- [ ] Community tab post
- [ ] Social media posts
- [ ] Pinned comment
- [ ] Discord announcement

**Follow-Up:**
- [ ] Respond to comments (first 24 hours)
- [ ] Monitor analytics
- [ ] Note improvements for next video
