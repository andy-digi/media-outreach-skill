#!/usr/bin/env bash
# Rebuild dist/media-outreach.zip, the file you upload to Claude, from skill/media-outreach.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p dist
rm -f dist/media-outreach.zip
(cd skill && zip -qr ../dist/media-outreach.zip media-outreach -x '*/__pycache__/*' '*.pyc' '*/.DS_Store')
unzip -l dist/media-outreach.zip | grep -q " media-outreach/SKILL.md$" && echo "Built dist/media-outreach.zip"
