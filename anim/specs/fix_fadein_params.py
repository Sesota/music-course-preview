import re
import sys

files = [
    "lesson02_complete_piece.py",
    "lesson02_evolving.py", 
    "lesson02_layering.py",
    "lesson02_melodic_rhythm.py",
    "lesson02_probability.py"
]

for filename in files:
    with open(filename, 'r') as f:
        content = f.read()
    
    # Pattern to match FadeIn with from_obj and to_obj
    # Replace with just target=to_obj
    pattern = r'FadeIn\(\s*from_obj=([^,]+),\s*to_obj=([^,]+),\s*duration=([^\)]+)\)'
    replacement = r'FadeIn(\n                target=\2,\n                duration=\3)'
    
    content = re.sub(pattern, replacement, content, flags=re.MULTILINE | re.DOTALL)
    
    with open(filename, 'w') as f:
        f.write(content)
    
    print(f"✓ Fixed {filename}")

print("Done!")
