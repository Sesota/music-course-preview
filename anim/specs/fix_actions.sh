#!/bin/bash
# Fix invalid actions in lesson02 specs

cd "$(dirname "$0")"

echo "Fixing invalid actions in lesson02 specs..."

# For each file with invalid actions
for file in lesson02_bass.py lesson02_complete_piece.py lesson02_evolving.py lesson02_layering.py lesson02_melodic_rhythm.py lesson02_multiple_automation.py lesson02_probability.py; do
    echo "Processing $file..."
    
    # Remove Transform and Indicate from imports
    sed -i 's/, Transform, Indicate//' "$file"
    sed -i 's/, Transform//' "$file"
    sed -i 's/, Indicate//' "$file"
    
    # Replace Transform() actions with FadeIn()
    sed -i 's/Transform(/FadeIn(/' "$file"
    
    # Replace Indicate() actions with FadeIn()
    sed -i 's/Indicate(/FadeIn(/' "$file"
    
    echo "  ✓ Fixed $file"
done

echo "Done! All action fixes applied."
