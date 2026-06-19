# Music Course Development Backlog

**Last Updated:** December 02, 2025
**Status:** Active Development

---

## Vision Statement

Create an immersive, visual-first music theory and live-coding course for complete beginners. Every abstract concept should be visualized through animations that bridge the gap between code and sound.

---

## Project Philosophy

**Workflow**: Iterative development - ship working PoC, refine based on coach feedback
**Aesthetic**: 3Blue1Brown minimalism - impactful visualizations that stick in minds
**Audio**: Patterns must play actual music - audio is crucial for learning
**Content**: Lessons are video scripts - MDX becomes narrated, concatenated video parts
**Speed**: Fast rendering for rapid review, adjust timing in refinement phase

## Current Focus: Lesson 01 Enhancement

### Core Problem
- **Too much text, not enough visuals**
- Animation-to-text ratio is too low
- Need more "in-between" animations to maintain visual engagement
- Abstract concepts (cycles, timing, patterns) need continuous visual reinforcement

---

## Active Ideas & Proposals

### 🎯 PRIORITY 1: Visual Density Increase for Lesson 01

#### **Idea #1: The Reference Beat - Visual Foundation**

**Core Concept:**
Establish `"bd*4, ~ sn ~ sn, hh*8"` as THE foundational pattern throughout Lesson 01. Visualize it in multiple ways to build deep intuition.

**Proposed Visualizations:**

1. **Linear/Sequential View (DAW-style)**
   - Horizontal timeline like a DAW sequencer
   - Three lanes (Kick, Snare, Hi-hat)
   - Events as blocks/dots on the timeline
   - Playhead sweeping left-to-right
   - **Use Cases:**
     - Show how events are distributed in time
     - Demonstrate BPM changes (timeline speeds up/slows down)
     - Illustrate simultaneous layering

2. **Circular View (Cycle Visualization)**
   - Three concentric circles (inner=kick, middle=snare, outer=hi-hat)
   - Events as dots around the circle
   - Rotating playhead showing "one cycle"
   - **Use Cases:**
     - Visualize the loop nature of cycles
     - Show how all layers complete in the same cycle duration
     - Compare different CPS speeds (faster rotation)

3. **Hybrid View (DAW ↔ Circle Transformation)**
   - Animate the linear timeline morphing into a circle
   - Show that they're the same thing, different representations
   - **Key Insight:** "The end connects back to the beginning"

**Status:** ✅ Approved - Implementation Starting

**Design Decisions:**
- 3Blue1Brown minimal aesthetic (clean, functional, impactful)
- Extensive voiceovers + pattern audio playback
- Fast rendering for iteration (adjust speed in refinement)
- May replace/refactor existing CycleClock animation
- DAW style inspired by `synthet` channel (generic, minimal)

**Audio Strategy:**
- Voiceovers: Use gTTS placeholders
- Pattern Audio: Export from Strudel (workflow TBD)
- Sync: Voiceover explains, pattern audio plays during visualization

**Implementation Progress:**
1. ✅ Update framework files with project philosophy
2. ✅ Create detailed animation specs (3 complete specs)
3. ✅ Implement `PatternParser` and `ReferencePatternVisualizer` utilities
4. ✅ Complete linear animation PoC (`lesson01_reference_linear.py`)
5. ✅ **RENDERED & DEBUGGED** linear animation (34.5s, 480p15, 737KB)
   - Fixed: ManimColor.hex attribute error → position-based layer detection
   - Fixed: Empty VGroup error → corrected y-position thresholds
   - Output: `media/videos/lesson01_reference_linear/480p15/ReferenceLinear.mp4`
6. ✅ User review & feedback - **Added dot pulse effect on playhead hit**
7. ✅ Implement circular animation (`lesson01_reference_circular.py`)
   - Fixed: Negative wait duration → max(0.1, duration)
   - Output: `media/videos/lesson01_reference_circular/480p15/ReferenceCircular.mp4`
8. ✅ Implement morph animation (`lesson01_reference_morph.py`)
   - Fixed: Multiple negative wait durations
   - Output: `media/videos/lesson01_reference_morph/480p15/LinearToCircularMorph.mp4`
9. ✅ Document Strudel audio export workflow → `docs/STRUDEL_AUDIO_EXPORT.md`
   - 5 approaches documented
   - Recommended phased workflow
   - Not a blocker - animations work without it
10. ✅ Pattern audio playback plan captured (`docs/pattern-audio-playback-plan.md`)
   - Clarified concept, goals, integration points, open questions
11. ✅ Pattern audio plumbing + helper scripts
   - `scripts/mix_voiceover_with_pattern.py` (ffmpeg ducking utility)
   - `VoiceoverHelpers.play_pattern_audio()` available to every scene
12. ✅ Headless Strudel exporter CLI (first pass)
   - `scripts/export_strudel_audio.mjs` streams Strudel through `web-audio-engine` and prints WAVs to `public/anim/audio`
   - `npm run export:audio -- --pattern "..." --out ...` replaces the removed Python generator (now with `--warmup` to preload samples)
13. 🔄 Asset refresh
   - Re-render Lesson 01 reference stem (and future stems) using the new CLI once preroll/caching refinements land

**Current Status:** ✅✅✅ ALL THREE ANIMATIONS COMPLETE!

**Render Command:**
```bash
cd /path/to/music-course/anim
poetry run manim -ql lesson01_reference_linear.py ReferenceLinear
# Higher quality: poetry run manim -qm [...]
```

**Framework Update:** ✅ Encoded "always render & debug" rule in all agent files

---

## 💡 BRAINSTORM: Equal Temperament Mini-Lesson

### Feature: "When a Piano's In Tune, It's Actually Out of Tune"

**Status:** Idea Processing Complete → Awaiting User Decision  
**Captured:** [Current Date]  
**Proposed By:** User + Gemini Brainstorm

---

#### 📋 VERBATIM IDEA CAPTURE

> A mini-lesson about "When A Piano's In Tune, It's Actually Out of Tune" — exploring Equal Temperament through 3Blue1Brown-style Manim visualizations. The core insight: the 12-note octave cannot be tuned to favor octaves, 3rds, AND 5ths simultaneously because of mathematical incompatibilities between powers of 2, 3/2, and 5/4.

**Gemini's Initial Suggestions:**
1. **The Spiral of Failure** — Circle of Fifths as a 3D spiral that fails to close. Start at C, multiply by 3/2 twelve times. (3/2)^12 ≈ 129.746 vs 2^7 = 128. The gap is the Pythagorean Comma.
2. **The 3rd Dimension Twist** — 2D grid where X-axis = Perfect Fifths (3/2) and Y-axis = Major Thirds (5/4). Show that (5/4)^3 = 125/64 ≈ 1.953, not 2.0.
3. **The Fix** — Animate the spiral compressing into a flat circle, showing each note being "bent" to close the gap.

---

#### 🎯 CORE EDUCATIONAL VALUE

**The "Aha Moment":**  
Perfect harmony is mathematically impossible. What we hear as "in tune" on a piano is actually a clever compromise where every interval is slightly wrong, but consistently wrong enough that our ears accept it as correct.

**Problem It Solves:**
- **For beginners:** Demystifies why computers use numbers for notes (they're already approximations!)
- **For musicians:** Reveals the hidden math behind why keyboard instruments can play in any key
- **For coders:** Shows real-world example of "good enough" engineering vs. mathematical perfection

**Why It Matters for Strudel Learners:**
- Reinforces that `note(0)` through `note(12)` are **discrete approximations** of continuous frequencies
- Explains why digital music naturally uses equal temperament (12-tone equally spaced divisions)
- Builds intuition for why `note(7)` sounds "right" (it's close to 3/2 ratio) but is actually slightly flat

**Connection to Existing Content:**
- Lesson 03 (Melody) introduces notes as numbers but doesn't explain WHY they're spaced that way
- This fills the gap between "here's how to use notes" and "here's why they work this way"
- Natural extension after learners are comfortable with scales

---

#### 🌈 ALTERNATIVE APPROACHES

##### **Variation 1: The Frequency Journey**
**Concept:** Start with a single note vibrating, show its frequency doubling to get the octave. Then show stacking perfect fifths (×3/2) and major thirds (×5/4) and watch them fail to align with octaves.

**Visualization:**
- Animated sine waves at different frequencies
- Stacking visual: Each multiplication creates a new layer
- Red "MISMATCH" markers where pure intervals don't line up with octaves
- Equal temperament overlay shows the compromise

**Pros:** Most accessible for complete beginners  
**Cons:** Less visually striking than 3D spiral

---

##### **Variation 2: The Circle That Won't Close (3D Spiral)**
**Concept:** Circle of Fifths rendered as a 3D helix. Start at C (0°), each fifth moves 30° around circle and slightly up in z-axis. After 12 fifths, it doesn't return to the starting point—it's a spiral, not a circle.

**Visualization:**
1. **Scene 1:** Build the spiral note-by-note (C → G → D → A → E → B → F# → ...)
2. **Scene 2:** Rotate camera to reveal it's 3D and doesn't close
3. **Scene 3:** Zoom out to show "Pythagorean Comma" gap between start and end
4. **Scene 4:** Compress spiral vertically (equal temperament adjustment) until endpoints meet

**Pros:** Stunning 3D reveal moment, extremely 3Blue1Brown-esque  
**Cons:** Requires 3D Manim skills (ThreeDScene), more complex to implement

---

##### **Variation 3: The Grid of Compromise**
**Concept:** 2D lattice where X = fifths, Y = thirds. Pure intervals create a tilted grid. Equal temperament overlays a rigid 12-point circle on top, showing how each pure interval gets slightly bent.

**Visualization:**
- Animated grid construction showing pure ratios as dots
- Grid doesn't align with 12-tone circle overlay
- Arrows showing how much each note gets "tuned away" from pure
- Color intensity = amount of detuning (darker = more compromise)

**Pros:** Shows both fifths AND thirds simultaneously  
**Cons:** More abstract, might overwhelm beginners

---

##### **Variation 4: The Beating Demo (Simplest PoC)**
**Concept:** Play two sine tones simultaneously. When perfectly in tune (pure ratio), they're stable. When using equal temperament intervals, show visible "beating" (amplitude modulation).

**Visualization:**
- Two sine waves: one fixed, one adjustable
- Pure 5th (3/2 = 1.5×): Waves sync perfectly, no beating
- Equal tempered 5th (2^(7/12) ≈ 1.498×): Subtle wavering/beating visible
- Scope display showing interference pattern

**Pros:** Extremely simple, can be first PoC, audio makes it concrete  
**Cons:** Less visually impressive, requires good audio rendering

---

##### **Variation 5: The Dream Version (Complex)**
**Concept:** Interactive 3D pitch lattice with audio playback. Click any note to hear it. Toggle between "Pure Tuning" and "Equal Temperament" modes. Watch the lattice morph as intervals adjust.

**Visualization:**
- Full 3D navigable space with WebGL/Three.js
- Notes as glowing spheres connected by lines (intervals)
- Morphing animation between tuning systems
- Real-time audio synthesis on click

**Pros:** Maximum engagement, publishable as standalone tool  
**Cons:** Requires React Three Fiber, WebAudio API, 2-3 week implementation

---

#### 🎬 PROPOSED IMPLEMENTATION (Phased Approach)

##### **Phase 1: MVP - "The Beating Demo" (SHIP THIS FIRST)**
**Timeline:** 2-3 days  
**Complexity:** Simple  
**Deliverable:** 30-45 second animation showing pure vs. equal tempered intervals with visible beating

**Technical Requirements:**
- Reuse `manim_utils.py` waveform helpers (sine wave generation)
- Add `TuningComparison` helper to generate two frequencies side-by-side
- Use `play_pattern_audio()` or synthesize sine tones directly with NumPy
- Create interference pattern visualization (sum of two waveforms)

**Scene Breakdown:**
1. **Intro (5s):** Title: "Pure vs. Equal Temperament"
2. **Pure Fifth (10s):** Play 440 Hz + 660 Hz (3/2 ratio), show stable waveforms
3. **Equal Fifth (10s):** Play 440 Hz + 659.255 Hz (2^7/12), show beating
4. **Comparison (10s):** Side-by-side, highlight the difference
5. **Explanation (5s):** Text: "Equal temperament = consistent tuning, slight compromise"

**Success Criteria:**
- Renders successfully in <5 minutes
- Audio clearly demonstrates beating vs. no beating
- Visuals sync with audio
- User feedback: "I can SEE and HEAR the difference!"

---

##### **Phase 2: "The Spiral of Failure" (Medium Complexity)**
**Timeline:** 1 week  
**Complexity:** Medium (requires 3D Manim)  
**Deliverable:** 60-90 second animation showing Circle of Fifths as unclosed spiral

**Technical Requirements:**
- Use `ThreeDScene` from Manim
- Create `CircleOfFifthsSpiral` helper class
- Implement camera rotation animations
- Calculate exact positions for 12 fifths stacked vertically
- Add Pythagorean Comma visualization (gap between endpoints)

**Scene Breakdown:**
1. **Build the Spiral (20s):** Notes appear one by one, traveling around circle and up
2. **The Reveal (15s):** Camera rotates, revealing 3D structure
3. **The Gap (15s):** Zoom to show endpoints don't meet, label "Pythagorean Comma"
4. **The Fix (20s):** Compress spiral into flat circle (equal temperament)
5. **Wrap-up (10s):** Text: "Equal temperament: bend every note slightly to make all keys work"

**Reusable Components:**
- `SpiralBuilder` class for stacking geometric progressions
- `CameraOrbit` helper for cinematic 3D reveals
- `CompressionMorph` for spiral → circle transformation

---

##### **Phase 3: Grid + Spiral Combo (Feature-Complete)**
**Timeline:** 1.5 weeks  
**Complexity:** Medium-Complex  
**Deliverable:** Full 2-3 minute explainer with multiple visualizations

**Would Include:**
- Beating demo (Phase 1)
- Frequency multiplication visualization
- 3D spiral (Phase 2)
- 2D grid showing fifths + thirds
- Before/after comparison with audio examples

---

#### 🔌 INTEGRATION POINTS

##### **Where Does This Fit?**

**Option A: Standalone Mini-Lesson**
- Create new MDX page: `/lesson-appendix-tuning.mdx`
- Link from Lesson 03 sidebar as "Advanced: Why Notes Are Numbers"
- Position as optional deep-dive for curious learners

**Option B: Embedded in Lesson 03**
- Add section after "Understanding Pitch: Notes and Numbers" (line 35)
- Title: "Why These Numbers? The Math Behind Equal Temperament"
- ~300 words of text + 1 animation (Phase 1 MVP)

**Option C: YouTube Standalone**
- Produce as standalone video for YouTube/social media
- Drive traffic back to full course
- Include Strudel code examples at end showing how to use notes

**Recommendation:** Start with **Option A** (appendix page). If engagement is high, upgrade to Option B for Lesson 03 integration.

---

#### 🛠️ TECHNICAL REQUIREMENTS

##### **Existing Helpers to Reuse:**
- `manim_utils.py` → `Colors`, `AnimationHelpers`, `VoiceoverHelpers`
- `pattern_utils.py` → Audio stem integration (if adding Strudel examples)
- `animation_constants.py` → Typography, AudioLevels
- `video_dsl/` → Declarative scene builder (if using DSL approach)

##### **New Helpers Needed:**
1. **`TuningHelpers` class:**
   - `generate_pure_interval(base_freq, ratio)` → return two frequencies
   - `generate_equal_tempered_interval(base_freq, semitones)` → calculate ET frequency
   - `create_beating_visualization(freq1, freq2, duration)` → interference pattern
   - `create_frequency_ladder(start_freq, multiplier, steps)` → stacking ratios

2. **`SpiralGeometry` class (for Phase 2):**
   - `build_spiral_points(radius, height_per_step, steps)` → 3D coordinates
   - `animate_spiral_construction(scene, points, duration)` → build animation
   - `compress_to_circle(spiral_mobject, duration)` → morphing transformation

##### **Audio Strategy:**
- **Phase 1:** Generate sine tones with NumPy, no Strudel needed
- **Phase 2-3:** Option to add Strudel patterns demonstrating intervals:
  ```js
  // Pure fifth (perfect but can't modulate keys)
  note("0 7").s("sine").cps(1)
  
  // Equal tempered fifth (slightly flat but works in all keys)
  note("0 7").s("sine").detune(0).cps(1)
  ```

##### **Render Complexity:**
- Phase 1: Low (2D, simple shapes, <2 min render)
- Phase 2: Medium (3D, camera animations, ~5-10 min render)
- Phase 3: High (multiple scenes, 3D + 2D, ~15-20 min render)

---

#### 📊 IMPLEMENTATION COMPLEXITY MATRIX

| Approach | Visual Impact | Educational Clarity | Beginner-Friendly | Implementation Time | Render Time |
|----------|--------------|-------------------|------------------|-------------------|-------------|
| **Beating Demo** | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | 2-3 days | <5 min |
| **3D Spiral** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐ | 1 week | 5-10 min |
| **2D Grid** | ⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐ | 4-5 days | <5 min |
| **Frequency Journey** | ⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ | 3-4 days | <5 min |
| **Interactive 3D** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | 2-3 weeks | N/A (WebGL) |

---

#### ✅ NEXT ACTIONS

1. **User Decision Required:**
   - [ ] Approve concept for development?
   - [ ] Choose implementation approach (recommend Phase 1 MVP first)
   - [ ] Select integration point (Option A, B, or C)
   - [ ] Set priority (🎯 high, 💡 medium, 🔮 future)

2. **If Approved → Immediate Next Steps:**
   - [ ] Create `anim/specs/tuning_beating_demo.py` (Phase 1 MVP spec)
   - [ ] Implement `TuningHelpers` class in `anim/manim_utils.py`
   - [ ] Render initial PoC with low quality (-ql flag)
   - [ ] User review & feedback loop
   - [ ] Create MDX content for integration

3. **Handoff to Visual Designer Agent:**
   - Provide this spec + approved approach
   - Visual Designer implements animation code
   - **MANDATORY:** Render & debug before handoff continues
   - User reviews rendered video
   - Iterate until approved

---

#### 🤔 OPEN QUESTIONS FOR USER

##### **Scope & Priority:**
1. **Where should this live?**
   - Appendix page (low commitment, can cut if needed)
   - Lesson 03 embedded (higher visibility, requires tighter integration)
   - Standalone YouTube content (maximum reach, standalone effort)

2. **How deep should we go?**
   - Surface level: "Notes are approximations" + beating demo (30s video)
   - Medium depth: Beating demo + spiral visualization (90s video)
   - Deep dive: Full explainer with multiple visualizations (2-3 min video)

3. **Target audience sophistication?**
   - Complete beginners (focus on "why computers use numbers")
   - Musically literate learners (dive into ratios and intervals)
   - Math-curious learners (show full calculations and proofs)

##### **Technical Constraints:**
4. **3D Manim experience?**
   - Is `ThreeDScene` acceptable complexity?
   - Prefer staying in 2D for faster iteration?
   - Willing to experiment with 3D for high-impact visuals?

5. **Audio rendering workflow?**
   - Generate pure sine tones (simple, predictable)
   - Use Strudel for musical examples (requires audio export workflow)
   - Mix of both (sine tones for demos, Strudel for musical context)

##### **Content Strategy:**
6. **When to publish?**
   - After Lesson 03 is complete (bonus content)
   - Before Lesson 03 launch (integrated from start)
   - As YouTube teaser before course launch (marketing)

7. **How much music theory?**
   - Minimal (just show the visual, don't explain ratios deeply)
   - Moderate (explain 3/2 and 5/4 ratios, show calculations)
   - Full theory (Pythagorean comma, syntonic comma, temperament history)

---

#### 📚 REFERENCE MATERIALS

**Inspiration:**
- 3Blue1Brown style: Minimal, focused on single insight, cinematic camera moves
- Grant Sanderson's music theory videos (lockdown math series)
- Adam Neely's "Why It's Impossible To Tune A Piano" video

**Technical References:**
- Equal Temperament formula: `f = f₀ × 2^(n/12)` where n = semitones
- Pure fifth: 3/2 = 1.5000
- Equal tempered fifth: 2^(7/12) ≈ 1.4983
- Difference: ~2 cents (1 cent = 1/100 of a semitone)

**Existing Course Context:**
- Lesson 03 introduces `note()` function at line 83
- Current explanation: "0 = C, numbers are MIDI notes"
- Missing: WHY these specific frequency relationships exist

---

## Raw Ideas (Unsorted)

*This section captures ideas exactly as submitted, no filtering*

- [2025-12-02] Source: System Clock
  > Timestamp captured: 2025-12-02T08:02:55.821Z

- [2025-12-02] Source: User
  > in reference_morph, in side_by_side scene, the play-head of the circular one rotates around the center of the screen not around the tail of the arrow. (Reported at 2025-12-02T09:08:56.417Z)

- [2025-12-02] Source: User
  > in reference_linear, patterns in the layer overview should run much longer so each sound is more noticeable to viewers. (Reported at 2025-12-02T09:12:53.227Z)

- [2025-12-02] Source: User
  > Audio Effects video should play patterns in form of before/after while introducing the effects. (Reported at 2025-12-02T17:37:16.504Z)

---

## Completed Features

- **2026-02-12 · Equal Temperament Mini-Lesson**
  - "When a Piano's In Tune, It's Actually Out of Tune" — standalone appendix lesson
  - Phase 1: Beating Demo animation (`PureVsTempered`, 50s, 34 animations, 720p30)
  - Phase 2: 3D Spiral of Fifths animation (`SpiralOfFifths`, 75s, 43 animations, 720p30)
  - New utility: `anim/tuning_helpers.py` (TuningMath, WaveformHelpers, SpiralGeometry)
  - MDX page: `src/pages/lesson-appendix-tuning.mdx` with videos + interactive Strudel examples
  - Videos: `public/anim/videos/tuning_beating_demo.mp4`, `tuning_spiral_of_fifths.mp4`
  - Navigation: Added to sidebar as "📚 Appendix: Tuning"

- **2025-12-02 · AnimatorFix mini-patches**
  - CPS ↔ BPM tempo scenes regained backing audio by attaching the lesson reference stem to each metronome swing in `lesson01_swing_tempo.py`.
  - Kick drum distribution videos (`lesson01_cycle_clock.py` and `lesson01_mini_notation.py`) now reuse the reference dot-highlighting helpers, keeping indicators aligned with the playhead logic used in the reference specs.
  - Cycle lesson `cps_text` scene now pins its annotation to the left edge with an explicit offset, keeping the text outside the clock face.
  - Cycle clock CPS demo now displays `setcps(1.0)` with clearer margins so the annotation stays on-screen while signaling the exact tempo change.
  - Circular reference `circle_layers` scene now mirrors the linear layered-audio intro by enabling `RadialDotReveal` stem playback, so each ring's dots fade in with their matching sound.

---

## Archive (Future/Low Priority)

*Ideas that are interesting but not current focus*

---

## Decision Log

### 2025-11-22: Establishing the Agentic Framework
- **Decision:** Implement idea-to-video factory with custom agents
- **Rationale:** Enable rapid ideation and systematic development
- **Agents Created:** Idea Shaper, Visual Designer, Content Composer, Video Producer, Backlog Manager
- **Next Steps:** Test the system with real ideas

---

## Questions for Discussion

1. **Animation Style:** Should we go for minimalist/clean or colorful/playful?
2. **Pacing:** How many animations per 1000 words of text is optimal?
3. **Audio:** Should animations have sound effects synced to the pattern?
4. **Interactivity:** How much should be static video vs. interactive code?
5. **Accessibility:** How to make visualizations work for colorblind users?

---

## Metrics

### Current Status (as of 2025-12-02)
- **Ideas Captured:** 3
- **Features Specified:** 1
- **Animations Completed:** 6/9 with audio
- **Lessons Published:** 0

### Goals
- Ideas captured per week: 5+
- Ideas → Features conversion: 60%
- Features → Implemented: 40%
- Time from idea to video: <2 weeks

---

**How to Use This Backlog**

1. **Add Ideas:** Just dump them in the "Raw Ideas" section
2. **Process:** @idea-shaper will structure them
3. **Track:** @backlog-manager maintains status
4. **Execute:** Other agents implement features
5. **Review:** Check metrics weekly
