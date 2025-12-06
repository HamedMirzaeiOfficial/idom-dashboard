#!/usr/bin/env python
"""
Script to migrate icons from nested structure to flat structure
icons/bold/settings/home.svg -> icons/bold/home.svg
icons/linear/settings/home.svg -> icons/linear/home.svg
"""
import os
import shutil
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
ICONS_SRC = BASE_DIR / "core" / "static_files" / "icons"
ICONS_DEST = BASE_DIR / "core" / "static_files" / "icons_new"

# Mapping of old paths to new simple names
ICON_MAPPING = {
    # Bold icons
    "bold/settings/home.svg": "bold/home.svg",
    "bold/time/history.svg": "bold/history.svg",
    "bold/users/users_group_rounded.svg": "bold/users_group_rounded.svg",
    "bold/list/checklist.svg": "bold/checklist.svg",
    "bold/notes/document.svg": "bold/document.svg",
    "bold/settings/settings.svg": "bold/settings.svg",
    "bold/security/shield_check.svg": "bold/shield_check.svg",
    "bold/settings/settings_minimalistic.svg": "bold/settings_minimalistic.svg",
    
    # Linear icons
    "linear/settings/home.svg": "linear/home.svg",
    "linear/time/history.svg": "linear/history.svg",
    "linear/users/users_group_rounded.svg": "linear/users_group_rounded.svg",
    "linear/list/checklist.svg": "linear/checklist.svg",
    "linear/notes/document.svg": "linear/document.svg",
    "linear/settings/api.svg": "linear/api.svg",
    "linear/settings/settings.svg": "linear/settings.svg",
    "linear/security/shield_check.svg": "linear/shield_check.svg",
    "linear/settings/settings_minimalistic.svg": "linear/settings_minimalistic.svg",
    
    # Widget icons
    "linear/users/user_check.svg": "linear/user_check.svg",
    "linear/users/user_cross.svg": "linear/user_cross.svg",
    "linear/users/user_time.svg": "linear/user_time.svg",
    "linear/ui/danger_square.svg": "linear/danger_square.svg",
    "linear/ui/check_square.svg": "linear/check_square.svg",
    "linear/ui/danger_triangle.svg": "linear/danger_triangle.svg",
    "linear/ui/info_circle.svg": "linear/info_circle.svg",
    "linear/time/clock_time.svg": "linear/clock_time.svg",
    "linear/time/clock_square.svg": "linear/clock_square.svg",
    "linear/video_audio_sound/camera_minimalistic.svg": "linear/camera_minimalistic.svg",
    "linear/arrows/alt_arrow_right.svg": "linear/alt_arrow_right.svg",
    "linear/arrows/alt_arrow_up.svg": "linear/alt_arrow_up.svg",
    "linear/business/course_up.svg": "linear/course_up.svg",
    "linear/business/course_down.svg": "linear/course_down.svg",
    "linear/search/enter.svg": "linear/enter.svg",
    "linear/notifications/bell.svg": "linear/bell.svg",
}

def migrate_icons():
    """Copy icons to new flat structure"""
    # Create destination directories
    (ICONS_DEST / "bold").mkdir(parents=True, exist_ok=True)
    (ICONS_DEST / "linear").mkdir(parents=True, exist_ok=True)
    
    copied = 0
    not_found = []
    
    for old_path, new_path in ICON_MAPPING.items():
        src_file = ICONS_SRC / old_path
        dest_file = ICONS_DEST / new_path
        
        if src_file.exists():
            # Create parent directory if needed
            dest_file.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src_file, dest_file)
            copied += 1
            print(f"✓ Copied: {old_path} -> {new_path}")
        else:
            not_found.append(old_path)
            print(f"✗ Not found: {old_path}")
    
    print(f"\nCopied {copied} files")
    if not_found:
        print(f"Not found {len(not_found)} files:")
        for path in not_found:
            print(f"  - {path}")

if __name__ == "__main__":
    migrate_icons()

