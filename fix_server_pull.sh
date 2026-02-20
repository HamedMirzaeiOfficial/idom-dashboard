#!/bin/bash
# Script to fix Git pull issue on server
# This removes db.sqlite3 from Git tracking and pulls the latest changes

echo "Removing db.sqlite3 from Git tracking..."
git rm --cached db.sqlite3

echo "Pulling latest changes from origin/main..."
git pull origin main

echo "Checking if templates are available..."
if [ -f "employee/templates/employee/list.html" ]; then
    echo "✓ Template file exists: employee/templates/employee/list.html"
else
    echo "✗ Template file NOT found!"
fi

echo "Done!"
