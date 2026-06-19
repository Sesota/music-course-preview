# Plan: Decouple Reference Pattern Animations from Hardcoded Content

Based on comprehensive analysis, here are **35+ locations** where `"bd*4, ~ sn ~ sn, hh*8"` structure is hardcoded. The plan addresses them in priority order:

## Analysis Summary

| Category | Count | Risk Level |
|----------|-------|------------|
| **Pattern structure** | 4 locations | HIGH |
| **Three-layer assumptions** | 8 locations | HIGH |
| **Instrument names** | 4 locations | MEDIUM |
| **Function signatures** | 6 locations | HIGH |
| **Voiceover text** | 6 locations | LOW (content) |
| **Constants (radii, thresholds)** | 5 locations | HIGH |
| **Audio files** | 2 locations | MEDIUM |

**Total hardcoded dependencies: ~35 locations across 6 files**

## Refactoring Steps

### Step 0: Create Strudel CLI wrapper for pattern parsing

**What**: Leverage Strudel's existing parser instead of rebuilding in Python
- Create Node.js CLI script that uses `@strudel/mini` package
- Parse patterns using Strudel's battle-tested parser (handles all edge cases)
- Return metadata as JSON for Python consumption
- Install as reusable tool in the project

**Why Strudel over custom Python parser:**
- ✅ Already handles complex mini-notation (brackets, euclidean rhythms, operations)
- ✅ Provides accurate event timing (fractions, not just counts)
- ✅ Well-tested with 40+ test cases
- ✅ Returns proper AST with all syntax elements
- ✅ ~100ms subprocess overhead is negligible for pre-processing

**Affected locations**:
- `anim/strudel_metadata_cli.mjs` (new file)
- `/path/to/strudel/packages/mini` (existing Strudel installation)

**Implementation details**:

**Create `anim/strudel_metadata_cli.mjs`:**
```javascript
#!/usr/bin/env node
import { mini, getLeaves } from '@strudel/mini';
import '@strudel/core/euclid.mjs';

const pattern = process.argv[2];

if (!pattern) {
  console.error(JSON.stringify({ error: 'No pattern provided' }));
  process.exit(1);
}

try {
  // Split into layers (comma-separated in Strudel means stack/parallel)
  const layers = pattern.split(',').map(s => s.trim());

  // Parse full pattern to get all events
  const parsed = mini(pattern);
  const allEvents = parsed.queryArc(0, 1);

  // Extract instrument name from each layer
  const layerInstruments = layers.map(layer => {
    const leaves = getLeaves(`"${layer}"`, 0);
    // Find first non-rest atom
    const first = leaves.find(l => l.source_ !== '~' && l.source_ !== '-');
    return first ? first.source_ : 'silence';
  });

  // Count events per layer
  const eventsPerLayer = layers.map(layer => {
    try {
      const p = mini(layer);
      return p.queryArc(0, 1).length;
    } catch {
      return 0;
    }
  });

  // Map sample names to readable instrument names
  const SAMPLE_NAME_MAP = {
    'bd': 'kick',
    'sn': 'snare',
    'sd': 'snare',
    'hh': 'hihat',
    'oh': 'open-hat',
    'ch': 'closed-hat',
    'cp': 'clap',
    'rs': 'rimshot',
    'lt': 'low-tom',
    'mt': 'mid-tom',
    'ht': 'high-tom',
    'cy': 'cymbal',
    'cb': 'cowbell'
  };

  const readableNames = layerInstruments.map(
    inst => SAMPLE_NAME_MAP[inst] || inst
  );

  console.log(JSON.stringify({
    pattern_text: pattern,
    layer_count: layers.length,
    layer_strings: layers,
    instrument_names: readableNames,
    raw_instrument_names: layerInstruments,
    events_per_layer: eventsPerLayer,
    total_events: allEvents.length,
    events: allEvents.map(h => ({
      value: h.value,
      start: h.part.begin.toString(),
      end: h.part.end.toString()
    }))
  }, null, 2));
} catch (err) {
  console.error(JSON.stringify({
    error: err.message,
    stack: err.stack
  }));
  process.exit(1);
}
```

**Test the CLI:**
```bash
cd /path/to/music-course/anim
chmod +x strudel_metadata_cli.mjs
node strudel_metadata_cli.mjs "bd*4, ~ sn ~ sn, hh*8"
```

**Expected output:**
```json
{
  "pattern_text": "bd*4, ~ sn ~ sn, hh*8",
  "layer_count": 3,
  "layer_strings": ["bd*4", "~ sn ~ sn", "hh*8"],
  "instrument_names": ["kick", "snare", "hihat"],
  "raw_instrument_names": ["bd", "sn", "hh"],
  "events_per_layer": [4, 2, 8],
  "total_events": 14
}
```

**Dependencies**: Requires `/path/to/strudel` to be installed with `@strudel/mini` package

---

### Step 1: Create pattern metadata extractor in `pattern_utils.py`

**What**: Extract pattern metadata using Strudel's parser via subprocess
- Call Strudel CLI wrapper (from Step 0) to parse patterns
- Parse JSON output into Python `PatternMetadata` dataclass
- Handle errors gracefully with fallback/defaults
- Cache results to avoid repeated subprocess calls

**Affected locations**:
- `animation_constants.py` line 33 (MINI_NOTATION constant)
- `pattern_utils.py` (new functionality)

**Implementation details**:
```python
import subprocess
import json
from pathlib import Path
from dataclasses import dataclass
from typing import List, Tuple, Optional
from functools import lru_cache

@dataclass
class PatternMetadata:
    pattern_text: str
    layer_count: int
    layer_strings: List[str]  # ["bd*4", "~ sn ~ sn", "hh*8"]
    instrument_names: List[str]  # ["kick", "snare", "hihat"]
    raw_instrument_names: List[str]  # ["bd", "sn", "hh"]
    events_per_layer: List[int]  # [4, 2, 8]
    total_events: int
    events: List[Tuple[str, str, str]]  # [(value, start, end), ...]

@lru_cache(maxsize=32)
def extract_pattern_metadata(pattern_text: str) -> PatternMetadata:
    """
    Extract metadata from mini-notation pattern using Strudel's parser.

    Uses Node.js subprocess to invoke Strudel's @strudel/mini package,
    which provides accurate parsing of all mini-notation features.

    Args:
        pattern_text: Mini-notation pattern string (e.g., "bd*4, ~ sn ~ sn, hh*8")

    Returns:
        PatternMetadata with layer count, instruments, event counts, etc.

    Raises:
        RuntimeError: If Strudel CLI fails or returns invalid JSON
    """
    cli_path = Path(__file__).parent / 'strudel_metadata_cli.mjs'

    if not cli_path.exists():
        raise RuntimeError(
            f"Strudel CLI wrapper not found at {cli_path}. "
            "Run Step 0 to create it."
        )

    try:
        result = subprocess.run(
            ['node', str(cli_path), pattern_text],
            capture_output=True,
            text=True,
            timeout=5,  # 5 second timeout
            check=True
        )

        data = json.loads(result.stdout)

        if 'error' in data:
            raise RuntimeError(f"Strudel parser error: {data['error']}")

        return PatternMetadata(
            pattern_text=data['pattern_text'],
            layer_count=data['layer_count'],
            layer_strings=data['layer_strings'],
            instrument_names=data['instrument_names'],
            raw_instrument_names=data['raw_instrument_names'],
            events_per_layer=data['events_per_layer'],
            total_events=data['total_events'],
            events=[
                (e['value'], e['start'], e['end'])
                for e in data.get('events', [])
            ]
        )

    except subprocess.TimeoutExpired:
        raise RuntimeError(f"Strudel CLI timed out parsing: {pattern_text}")
    except subprocess.CalledProcessError as e:
        raise RuntimeError(
            f"Strudel CLI failed with code {e.returncode}: {e.stderr}"
        )
    except json.JSONDecodeError as e:
        raise RuntimeError(
            f"Invalid JSON from Strudel CLI: {e}\nOutput: {result.stdout}"
        )
    except KeyError as e:
        raise RuntimeError(
            f"Missing expected field in Strudel output: {e}\n"
            f"Data: {data}"
        )

# Helper for backward compatibility
def get_layer_count(pattern_text: str) -> int:
    """Quick helper to get just the layer count."""
    return extract_pattern_metadata(pattern_text).layer_count

def get_instrument_names(pattern_text: str) -> List[str]:
    """Quick helper to get just the instrument names."""
    return extract_pattern_metadata(pattern_text).instrument_names
```

**Error handling example:**
```python
try:
    metadata = extract_pattern_metadata("bd*4, sn*2")
except RuntimeError as e:
    print(f"Failed to parse pattern: {e}")
    # Fall back to default 3-layer pattern
    metadata = extract_pattern_metadata("bd*4, ~ sn ~ sn, hh*8")
```

**Dependencies**: Step 0 (needs Strudel CLI wrapper)

---

### Step 2: Update `ReferencePattern` constants to accept metadata

**What**: Replace fixed-size tuples with dynamic sequences
- Replace `Tuple[str, str, str]` with `Sequence[str]` for labels/colors/positions
- Make `CIRCULAR_RADII` generate dynamically: `[base + i*step for i in range(n_layers)]`
- Remove `INNER/OUTER_RADIUS_THRESHOLD`, calculate from radii instead

**Affected locations**:
- `animation_constants.py` lines 40-48 (TIMELINE_LABELS, TIMELINE_LABEL_COLORS, TIMELINE_LABEL_Y_POSITIONS)
- `animation_constants.py` line 51 (CIRCULAR_RADII)
- `animation_constants.py` lines 52-53 (INNER_RADIUS_THRESHOLD, OUTER_RADIUS_THRESHOLD)

**Implementation details**:
```python
# Before (hardcoded):
TIMELINE_LABELS: Tuple[str, str, str] = ("Kick", "Snare", "Hi-hat")
CIRCULAR_RADII: Tuple[float, float, float] = (1.5, 2.0, 2.5)

# After (dynamic):
@staticmethod
def generate_timeline_labels(metadata: PatternMetadata) -> Sequence[str]:
    return [name.capitalize() for name in metadata.instrument_names]

@staticmethod
def generate_circular_radii(layer_count: int, base=1.5, step=0.5) -> Sequence[float]:
    return [base + i * step for i in range(layer_count)]

@staticmethod
def calculate_radius_thresholds(radii: Sequence[float]) -> Sequence[float]:
    # Return midpoints between consecutive radii
    return [(radii[i] + radii[i+1]) / 2 for i in range(len(radii) - 1)]
```

**Dependencies**: Step 1 (needs PatternMetadata)

---

### Step 3: Refactor grouping functions to accept layer count

**What**: Make dot grouping functions work with arbitrary layer counts
- `group_dots_by_layer(dots, timeline_height, n_layers)` - generate predicates dynamically
- `group_dots_by_radius(dots, radii)` - calculate thresholds from radii list
- Return `List[VGroup]` instead of 3-tuple

**Affected locations**:
- `reference_scene_utils.py` lines 26-35 (group_dots_by_layer)
- `reference_scene_utils.py` lines 38-51 (group_dots_by_radius)
- `pattern_utils.py` lines 127-132, 178 (lane_spacing calculation)

**Implementation details**:
```python
# Before:
def group_dots_by_layer(dots, timeline_height):
    lane_spacing = timeline_height / 4
    predicates = [
        lambda d: d.get_center()[1] > lane_spacing / 2,
        lambda d: abs(d.get_center()[1]) <= lane_spacing / 2,
        lambda d: d.get_center()[1] < -lane_spacing / 2,
    ]
    return tuple(VGroup(*[d for d in dots if pred(d)]) for pred in predicates)

# After:
def group_dots_by_layer(dots, timeline_height, n_layers):
    lane_spacing = timeline_height / (n_layers + 1)
    half_layer = n_layers // 2

    # Generate lane positions: [spacing, 0, -spacing] for 3 layers
    lane_positions = [lane_spacing * (half_layer - i) for i in range(n_layers)]

    # Create predicates for each lane with tolerance
    tolerance = lane_spacing / 2
    predicates = [
        lambda d, pos=pos: abs(d.get_center()[1] - pos) < tolerance
        for pos in lane_positions
    ]
    return [VGroup(*[d for d in dots if pred(d)]) for pred in predicates]

# Before:
def group_dots_by_radius(dots):
    inner_thresh_sq = ReferencePattern.INNER_RADIUS_THRESHOLD**2
    outer_thresh_sq = ReferencePattern.OUTER_RADIUS_THRESHOLD**2
    predicates = [...]
    return tuple(...)

# After:
def group_dots_by_radius(dots, radii: Sequence[float]):
    thresholds = calculate_radius_thresholds(radii)

    def radius_squared(d):
        return d.get_center()[0] ** 2 + d.get_center()[1] ** 2

    groups = []
    for i in range(len(radii)):
        if i == 0:
            pred = lambda d: radius_squared(d) < thresholds[0]**2
        elif i == len(radii) - 1:
            pred = lambda d: radius_squared(d) >= thresholds[-1]**2
        else:
            lower = thresholds[i-1]**2
            upper = thresholds[i]**2
            pred = lambda d: lower <= radius_squared(d) < upper
        groups.append(VGroup(*[d for d in dots if pred(d)]))
    return groups

def calculate_radius_thresholds(radii: Sequence[float]) -> Sequence[float]:
    return [(radii[i] + radii[i+1]) / 2 for i in range(len(radii) - 1)]
```

**Dependencies**: Step 2 (needs dynamic radius generation)

---

### Step 4: Update `animate_dots_by_layer` signature

**What**: Accept variable number of layer groups instead of fixed 3 arguments
- Change to `animate_dots_by_layer(scene, layer_groups: List[VGroup], animation_params=None)`
- Generate default lag_ratios/run_times if not provided
- Remove `kick_dots, snare_dots, hihat_dots` positional args

**Affected locations**:
- `reference_scene_utils.py` lines 54-68 (animate_dots_by_layer function)

**Implementation details**:
```python
# Before:
def animate_dots_by_layer(scene, kick_dots, snare_dots, hihat_dots):
    dot_groups = [kick_dots, snare_dots, hihat_dots]
    lag_ratios = [0.2, 0.3, 0.1]
    run_times = [1, 0.8, 1.2]
    # ...

# After:
@dataclass
class LayerAnimationParams:
    lag_ratio: float = 0.2
    run_time: float = 1.0
    wait_after: float = 0.5

def animate_dots_by_layer(
    scene,
    layer_groups: List[VGroup],
    params: Optional[List[LayerAnimationParams]] = None
):
    """Animate layer groups with configurable timing."""
    if params is None:
        # Generate default params with slight variation
        params = [
            LayerAnimationParams(
                lag_ratio=0.2 + i * 0.05,
                run_time=1.0 - i * 0.1,
                wait_after=0.5 if i < len(layer_groups) - 1 else 0
            )
            for i in range(len(layer_groups))
        ]

    for i, (dots, param) in enumerate(zip(layer_groups, params)):
        scene.play(LaggedStart(
            *[GrowFromCenter(d) for d in dots],
            lag_ratio=param.lag_ratio
        ), run_time=param.run_time)
        if param.wait_after > 0:
            scene.wait(param.wait_after)
```

**Dependencies**: Step 3 (functions now return List instead of tuple)

---

### Step 5: Refactor scene construction methods

**What**: Update scene classes to work with dynamic layer counts
- `_populate_events` / `_build_circular_layers` unpack groups as list not tuple
- Pass metadata to helper functions instead of hardcoded constants
- Update `_create_layer_labels` to accept labels/colors/positions from metadata

**Affected locations**:
- `lesson01_reference_linear.py` lines 115-116 (unpacking kick/snare/hihat)
- `lesson01_reference_linear.py` line 116 (animate_dots_by_layer call)
- `lesson01_reference_linear.py` lines 200-210 (_create_layer_labels)
- `lesson01_reference_circular.py` lines 71-72 (unpacking and animation)
- `lesson01_reference_morph.py` lines 328-332 (hardcoded colors)

**Implementation details**:
```python
# Before (lesson01_reference_linear.py):
kick_dots, snare_dots, hihat_dots = group_dots_by_layer(dots, timeline_height)
animate_dots_by_layer(self, kick_dots, snare_dots, hihat_dots)

# After:
layer_groups = group_dots_by_layer(dots, timeline_height, context.metadata.layer_count)
animate_dots_by_layer(self, layer_groups)

# Before (_create_layer_labels):
def _create_layer_labels(self, timeline):
    labels = VGroup()
    label_texts = ReferencePattern.TIMELINE_LABELS
    colors = ReferencePattern.TIMELINE_LABEL_COLORS
    positions = ReferencePattern.TIMELINE_LABEL_Y_POSITIONS
    for text, color, y_pos in zip(label_texts, colors, positions):
        label = Text(text, font_size=Typography.SMALL_LABEL, color=color)
        label.move_to(LEFT * ReferencePattern.TIMELINE_LABEL_X_OFFSET + UP * y_pos)
        labels.add(label)
    return labels

# After:
def _create_layer_labels(self, timeline, metadata: PatternMetadata):
    labels = VGroup()
    label_texts = ReferencePattern.generate_timeline_labels(metadata)
    colors = ReferencePattern.generate_timeline_colors(metadata)
    positions = ReferencePattern.generate_timeline_positions(metadata.layer_count)

    for text, color, y_pos in zip(label_texts, colors, positions):
        label = Text(text, font_size=Typography.SMALL_LABEL, color=color)
        label.move_to(LEFT * ReferencePattern.TIMELINE_LABEL_X_OFFSET + UP * y_pos)
        labels.add(label)
    return labels
```

**Dependencies**: Steps 1-4 (needs all infrastructure)

---

### Step 6: Update ReferencePatternContext to include metadata

**What**: Pass pattern metadata through scene initialization
- Add `metadata: PatternMetadata` to `ReferencePatternContext` dataclass
- Update `initialize_reference_scene` to extract and return metadata

**Affected locations**:
- `reference_scene_utils.py` lines 11-16 (ReferencePatternContext dataclass)
- `reference_scene_utils.py` lines 19-25 (initialize_reference_scene)

**Implementation details**:
```python
# Before:
@dataclass(frozen=True)
class ReferencePatternContext:
    pattern_text: str
    events: Sequence[Tuple[str, float, str]]

# After:
@dataclass(frozen=True)
class ReferencePatternContext:
    pattern_text: str
    events: Sequence[Tuple[str, float, str]]
    metadata: PatternMetadata

def initialize_reference_scene(scene, pattern_text: Optional[str] = None) -> ReferencePatternContext:
    """Configure voiceover support and return the baseline pattern context."""
    VoiceoverHelpers.setup_voiceover_service(scene)

    if pattern_text is None:
        pattern_text = ReferencePattern.MINI_NOTATION

    events = PatternParser.parse_mini_notation(pattern_text)
    metadata = extract_pattern_metadata(pattern_text)

    return ReferencePatternContext(
        pattern_text=pattern_text,
        events=events,
        metadata=metadata
    )
```

**Dependencies**: Step 1 (needs PatternMetadata)

---

### Step 7: Make voiceover text pattern-aware (optional)

**What**: Generate or template narration based on pattern structure
- Generate narration from metadata: `f"{count} {instrument}s"` or load from config
- Keep specific educational text in a separate config/template file
- Allow override for manual narration when needed

**Affected locations**:
- `lesson01_reference_linear.py` lines 101-103 (bd*4/snare/hihat narration)
- `lesson01_reference_linear.py` line 131 ("three layers")
- `lesson01_reference_circular.py` line 60 ("inner circle is kick...")

**Implementation details**:
```python
# Option A: Generate from metadata
def generate_layer_description(metadata: PatternMetadata) -> str:
    descriptions = []
    for instrument, count in zip(metadata.instrument_names, metadata.max_events_per_layer):
        descriptions.append(f"{instrument} plays {count} times")
    return ". ".join(descriptions) + "."

# Option B: Template-based
VOICEOVER_TEMPLATES = {
    "layer_intro": "Here are {layer_count} layers: {layer_list}",
    "layer_description": "{instrument}*{count} creates {count} evenly-spaced {instrument}s",
}

# Usage in scene:
text = generate_layer_description(context.metadata)
# OR
text = VOICEOVER_TEMPLATES["layer_intro"].format(
    layer_count=context.metadata.layer_count,
    layer_list=", ".join(context.metadata.instrument_names)
)
```

**Dependencies**: Step 1 (needs PatternMetadata)

---

### Step 8: Make audio paths configurable

**What**: Allow different patterns to use different audio files
- Accept audio file path as parameter instead of hardcoding
- Fall back to pattern-based naming convention
- Or generate audio on-the-fly using Strudel CLI (future)

**Affected locations**:
- `lesson01_reference_linear.py` lines 33-34 (PATTERN_AUDIO paths)

**Implementation details**:
```python
# Before:
PATTERN_AUDIO = Path(__file__).resolve().parent.parent / "public/anim/audio/lesson01_reference_pattern.wav"

# After:
def get_pattern_audio_path(pattern_text: str, short: bool = False) -> Path:
    """Get audio file path for a pattern, with fallback."""
    base_dir = Path(__file__).resolve().parent.parent / "public/anim/audio"

    # Try pattern-specific file first
    sanitized = pattern_text.replace(" ", "_").replace("*", "x").replace(",", "_")
    suffix = "_short" if short else ""
    pattern_audio = base_dir / f"pattern_{sanitized}{suffix}.wav"

    if pattern_audio.exists():
        return pattern_audio

    # Fall back to reference pattern audio
    return base_dir / f"lesson01_reference_pattern{suffix}.wav"

# Usage:
PATTERN_AUDIO = get_pattern_audio_path(context.pattern_text)
PATTERN_AUDIO_SHORT = get_pattern_audio_path(context.pattern_text, short=True)
```

**Dependencies**: None (standalone improvement)

---

## Implementation Order

1. **Step 0** → Create Strudel CLI wrapper
2. **Step 1** → Foundation (PatternMetadata extraction using Strudel)
3. **Step 6** → Pass metadata through context
3. **Step 2** → Update constants to use metadata
4. **Step 3** → Refactor grouping functions
5. **Step 4** → Update animation function
6. **Step 5** → Update scene classes
7. **Step 8** → Audio path flexibility
8. **Step 7** → Voiceover generation (optional polish)

## Testing Strategy

After each step, ensure current animations still work:
```bash
cd /path/to/music-course/anim
./run_manim_with_limit.sh --media_dir ../public/anim -ql --disable_caching lesson01_reference_linear.py ReferenceLinear
./run_manim_with_limit.sh --media_dir ../public/anim -ql --disable_caching lesson01_reference_circular.py ReferenceCircular
```

## Success Criteria

After refactoring, these should work without code changes:
- Different layer counts: `"bd*4, sn*2"` (2 layers) or `"bd*4, sn*2, hh*8, perc*16"` (4 layers)
- Different instruments: `"bass*2, melody*4, harmony*8"`
- Different event densities: `"kick ~ ~ ~, snare*8"`

The only required change should be passing a different `pattern_text` parameter.

## Further Considerations

### Color Palette Generation
For arbitrary instrument names, generate colors algorithmically:
```python
def generate_color_palette(n_colors: int) -> List[str]:
    """Generate HSL colors with even hue distribution."""
    return [
        color.to_hex(Color(hsl=(i / n_colors, 0.7, 0.6)))
        for i in range(n_colors)
    ]
```

### Backwards Compatibility
Keep a `use_legacy_pattern()` flag during transition to ensure existing renders work:
```python
if USE_LEGACY_MODE:
    metadata = PatternMetadata(
        pattern_text=ReferencePattern.MINI_NOTATION,
        layer_count=3,
        instrument_names=["kick", "snare", "hihat"],
        # ... hardcoded values
    )
```

### Strudel CLI Integration Benefits

**Why use Strudel's parser:**
- ✅ **Accurate parsing**: Handles all mini-notation features (brackets, euclidean, operations)
- ✅ **Battle-tested**: 40+ test cases in Strudel codebase
- ✅ **Precise timing**: Returns fractional event positions, not just counts
- ✅ **AST support**: Can inspect pattern structure if needed
- ✅ **Maintained**: Automatically gets updates as Strudel evolves
- ✅ **Low overhead**: ~100ms subprocess call is negligible for pre-processing

**Extending the parser:**

If you need additional metadata, edit `strudel_metadata_cli.mjs`:

```javascript
// Example: Add pattern complexity score
const complexityScore = layers.reduce((sum, layer) => {
  const hasSubdivisions = layer.includes('[');
  const hasEuclidean = layer.includes('(');
  const hasOps = /[*\/!]/.test(layer);
  return sum + (hasSubdivisions ? 2 : 0) + (hasEuclidean ? 3 : 0) + (hasOps ? 1 : 0);
}, 0);

console.log(JSON.stringify({
  // ... existing fields
  complexity_score: complexityScore
}));
```

The Python side automatically receives new fields via JSON.
