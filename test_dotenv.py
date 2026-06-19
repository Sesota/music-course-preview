#!/usr/bin/env python3
"""Test that .env file is loaded correctly"""

import os
import tempfile
from pathlib import Path

# Create a temporary .env file
test_env = """
TEST_VIDEO_AGENT_KEY=test-key-12345
TEST_ANOTHER_VAR=hello-world
"""

# Save current directory
original_dir = Path.cwd()

# Create temp directory with .env file
with tempfile.TemporaryDirectory() as tmpdir:
    tmpdir_path = Path(tmpdir)
    env_file = tmpdir_path / ".env"
    env_file.write_text(test_env)
    
    # Change to temp directory
    os.chdir(tmpdir)
    
    # Now import and test
    from dotenv import load_dotenv
    
    # Load .env
    loaded = load_dotenv()
    
    # Restore directory
    os.chdir(original_dir)
    
    # Check results
    print(f"✓ load_dotenv() returned: {loaded}")
    
    key = os.getenv("TEST_VIDEO_AGENT_KEY")
    var = os.getenv("TEST_ANOTHER_VAR")
    
    if key == "test-key-12345":
        print(f"✓ TEST_VIDEO_AGENT_KEY loaded correctly: {key}")
    else:
        print(f"✗ TEST_VIDEO_AGENT_KEY incorrect: {key}")
        exit(1)
    
    if var == "hello-world":
        print(f"✓ TEST_ANOTHER_VAR loaded correctly: {var}")
    else:
        print(f"✗ TEST_ANOTHER_VAR incorrect: {var}")
        exit(1)
    
    print("✓ All .env loading tests passed!")

