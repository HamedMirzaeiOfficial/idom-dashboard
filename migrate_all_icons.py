#!/usr/bin/env python
"""
Script to migrate ALL icons to a simple flat structure
and update all references in the codebase
"""
import os
import shutil
import re
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
ICONS_SRC = BASE_DIR / "core" / "static_files" / "icons"
ICONS_DEST = BASE_DIR / "core" / "static_files" / "icons_simple"

def get_all_icon_files():
    """Get all icon files from source directory"""
    icon_files = []
    for root, dirs, files in os.walk(ICONS_SRC):
        for file in files:
            if file.endswith(('.svg', '.png', '.jpg', '.jpeg')):
                full_path = Path(root) / file
                rel_path = full_path.relative_to(ICONS_SRC)
                icon_files.append(rel_path)
    return icon_files

def create_simple_path(old_path):
    """Convert nested path to simple path"""
    # icons/bold/settings/home.svg -> icons/bold/home.svg
    # icons/linear/users/user_check.svg -> icons/linear/user_check.svg
    parts = old_path.parts
    if len(parts) <= 2:
        return old_path  # Already simple
    
    # Keep bold/linear, remove middle directories
    style = parts[0]  # bold or linear
    filename = parts[-1]  # filename
    
    # Handle special cases - keep some directory names if needed
    # For now, just flatten everything
    return Path(style) / filename

def migrate_icons():
    """Copy all icons to new simple structure"""
    print("Starting icon migration...")
    
    # Create destination directories
    (ICONS_DEST / "bold").mkdir(parents=True, exist_ok=True)
    (ICONS_DEST / "linear").mkdir(parents=True, exist_ok=True)
    
    icon_files = get_all_icon_files()
    path_mapping = {}
    copied = 0
    skipped = 0
    
    for old_path in icon_files:
        new_path = create_simple_path(old_path)
        
        # Handle duplicate filenames by keeping the first one
        if new_path in path_mapping.values():
            # Check if we should keep this one or the existing one
            existing_old = [k for k, v in path_mapping.items() if v == new_path][0]
            # Prefer shorter paths (less nested)
            if len(old_path.parts) < len(existing_old.parts):
                # Replace with shorter path
                del path_mapping[existing_old]
                path_mapping[old_path] = new_path
                skipped += 1
            else:
                skipped += 1
                continue
        
        src_file = ICONS_SRC / old_path
        dest_file = ICONS_DEST / new_path
        
        if src_file.exists():
            dest_file.parent.mkdir(parents=True, exist_ok=True)
            
            # Only copy if destination doesn't exist or is different
            if not dest_file.exists() or src_file.stat().st_mtime > dest_file.stat().st_mtime:
                shutil.copy2(src_file, dest_file)
                path_mapping[old_path] = new_path
                copied += 1
                print(f"✓ {old_path} -> {new_path}")
            else:
                path_mapping[old_path] = new_path
    
    print(f"\n✓ Copied {copied} files")
    print(f"⊘ Skipped {skipped} duplicates")
    return path_mapping

def update_file_paths(path_mapping):
    """Update all icon paths in template files"""
    print("\nUpdating file paths...")
    
    # Create reverse mapping: new_path -> old_paths
    reverse_mapping = {}
    for old_path, new_path in path_mapping.items():
        old_str = str(old_path).replace('\\', '/')
        new_str = str(new_path).replace('\\', '/')
        if new_str not in reverse_mapping:
            reverse_mapping[new_str] = []
        reverse_mapping[new_str].append(old_str)
    
    # Find all template files
    template_dirs = [
        BASE_DIR / "templates",
        BASE_DIR / "main" / "templates",
    ]
    
    updated_files = []
    
    for template_dir in template_dirs:
        if not template_dir.exists():
            continue
            
        for file_path in template_dir.rglob("*.html"):
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                original_content = content
                
                # Update all icon paths
                for old_path, new_path in path_mapping.items():
                    old_str = str(old_path).replace('\\', '/')
                    new_str = str(new_path).replace('\\', '/')
                    
                    # Pattern 1: {% static 'icons/...' %}
                    pattern1 = r"\{\%\s+static\s+['\"]icons/" + re.escape(old_str) + r"['\"]\s+%\}"
                    replacement1 = f"{{% static 'icons/{new_str}' %}}"
                    content = re.sub(pattern1, replacement1, content)
                    
                    # Pattern 2: 'icons/...' or "icons/..."
                    pattern2 = r"['\"]icons/" + re.escape(old_str) + r"['\"]"
                    replacement2 = f"'icons/{new_str}'"
                    content = re.sub(pattern2, replacement2, content)
                
                if content != original_content:
                    with open(file_path, 'w', encoding='utf-8') as f:
                        f.write(content)
                    updated_files.append(file_path)
                    print(f"✓ Updated: {file_path.relative_to(BASE_DIR)}")
            except Exception as e:
                print(f"✗ Error updating {file_path}: {e}")
    
    print(f"\n✓ Updated {len(updated_files)} files")
    return updated_files

def main():
    print("=" * 60)
    print("Icon Migration Script")
    print("=" * 60)
    
    # Step 1: Migrate icons
    path_mapping = migrate_icons()
    
    # Step 2: Update file paths
    if path_mapping:
        update_file_paths(path_mapping)
    
    print("\n" + "=" * 60)
    print("Migration completed!")
    print("=" * 60)
    print("\nNext steps:")
    print("1. Review the changes")
    print("2. Test the application")
    print("3. If everything works, you can delete the old icons folder")
    print(f"   Old folder: {ICONS_SRC}")
    print(f"   New folder: {ICONS_DEST}")

if __name__ == "__main__":
    main()

