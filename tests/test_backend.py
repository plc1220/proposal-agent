#!/usr/bin/env python
"""Test script to verify FilesystemBackend configuration and basic operations."""
import os
import sys

# Add project root to path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from src.config import FS_BACKEND

def test_filesystem_backend():
    """Test basic filesystem backend operations."""
    print("🧪 Testing FilesystemBackend...")
    print(f"CWD: {FS_BACKEND.cwd}")
    print(f"Virtual mode: {FS_BACKEND.virtual_mode}")
    
    # Test write
    print("\n1. Testing write to /test.txt...")
    result = FS_BACKEND.write("/test.txt", "Hello from deepagents!")
    if result.error:
        print(f"   ❌ Write failed: {result.error}")
        return False
    else:
        print(f"   ✅ Write successful: {result.path}")
        
    # Test read
    print("\n2. Testing read from /test.txt...")
    content = FS_BACKEND.read("/test.txt")
    if content.startswith("Error"):
        print(f"   ❌ Read failed: {content}")
        return False
    else:
        print(f"   ✅ Read successful:")
        print(f"   {content}")
    
    # Test ls
    print("\n3. Testing ls /...")
    files = FS_BACKEND.ls_info("/")
    if files:
        print(f"   Files in workspace:")
        for f in files:
            print(f"   - {f['path']} ({'dir' if f['is_dir'] else 'file'})")
    else:
        print("   (empty)")
    
    print("\n✅ Backend test complete!")
    return True

if __name__ == "__main__":
    success = test_filesystem_backend()
    sys.exit(0 if success else 1)
