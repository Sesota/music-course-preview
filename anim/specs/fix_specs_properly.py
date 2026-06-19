#!/usr/bin/env python3
"""Fix lesson02 spec files to work with our video DSL system."""

import re
from pathlib import Path

SPECS_DIR = Path(__file__).parent

SYS_PATH_SETUP = '''"""
{docstring}
"""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from anim.animation_constants import Typography
'''

files_to_fix = [
    "lesson02_melodic_rhythm.py",
    "lesson02_bass.py",
    "lesson02_layering.py",
    "lesson02_evolving.py",
    "lesson02_complete_piece.py",
    "lesson02_probability.py",
]

def fix_file(filepath):
    """Fix a single spec file."""
    print(f"Fixing {filepath.name}...")
    
    with open(filepath, 'r') as f:
        content = f.read()
    
    # Extract docstring
    docstring_match = re.match(r'^"""([^"]+)"""', content, re.MULTILINE | re.DOTALL)
    if not docstring_match:
        print(f"  ⚠️  No docstring found in {filepath.name}")
        return
    
    docstring = docstring_match.group(1).strip()
    
    # Remove old imports and docstring
    content = re.sub(r'^"""[^"]+"""\s*', '', content, count=1, flags=re.MULTILINE | re.DOTALL)
    content = content.lstrip()
    
    # Add sys.path setup if not present
    if 'sys.path.insert' not in content:
        content = SYS_PATH_SETUP.format(docstring=docstring) + content
    
    # Fix FadeIn calls with from_obj/to_obj (multi-line aware)
    # Strategy: Find FadeIn( ... ), extract everything, keep only to_obj as target
    def replace_fadein(match):
        """Replace FadeIn with from_obj/to_obj to just target=to_obj."""
        full_text = match.group(0)
        indent = match.group(1)
        
        # Extract to_obj content
        to_obj_match = re.search(r'to_obj=(.+?)(?=,\s*duration=)', full_text, re.DOTALL)
        if not to_obj_match:
            return full_text  # Can't parse, leave as is
        
        to_obj_content = to_obj_match.group(1).strip()
        
        # Extract duration
        duration_match = re.search(r'duration=([0-9.]+)', full_text)
        duration = duration_match.group(1) if duration_match else "2.0"
        
        # Reconstruct FadeIn with just target
        return f'{indent}FadeIn(\n{indent}    target={to_obj_content},\n{indent}    duration={duration}\n{indent})'
    
    # Match FadeIn with from_obj (multi-line)
    pattern = r'(\s+)FadeIn\(\s*from_obj=.+?to_obj=.+?duration=[0-9.]+\s*\)'
    content = re.sub(pattern, replace_fadein, content, flags=re.DOTALL)
    
    # Write back
    with open(filepath, 'w') as f:
        f.write(content)
    
    print(f"  ✓ Fixed {filepath.name}")

def main():
    """Fix all spec files."""
    for filename in files_to_fix:
        filepath = SPECS_DIR / filename
        if filepath.exists():
            fix_file(filepath)
        else:
            print(f"  ⚠️  File not found: {filename}")
    
    print("\nAll fixes applied!")

if __name__ == "__main__":
    main()
