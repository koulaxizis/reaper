#!/bin/sh
# orOS Studio theme for REAPER 2.3.0 - installer for macOS and Linux (copies files only, needs no sudo)
# Usage: sh install.sh                                   (default REAPER resource folder)
#        sh install.sh "/path/to/REAPER resource folder"  (portable REAPER)
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
if [ -n "$1" ]; then
  RP=$1
elif [ "$(uname -s)" = "Darwin" ]; then
  RP="$HOME/Library/Application Support/REAPER"
else
  RP="${XDG_CONFIG_HOME:-$HOME/.config}/REAPER"
fi
if [ ! -d "$RP" ]; then
  echo "REAPER's resource folder was not found: $RP"
  echo "Start REAPER once, or pass the folder: sh install.sh \"/path/to/REAPER\""
  echo "(REAPER shows it under Options > Show REAPER resource path in explorer/finder.)"
  exit 1
fi
mkdir -p "$RP/ColorThemes" "$RP/Scripts/orOS Studio"
cp -f "$HERE/orOS Studio.ReaperThemeZip" "$RP/ColorThemes/"
cp -f "$HERE/Scripts/"*.lua "$RP/Scripts/orOS Studio/"
echo
echo "Installed:"
echo "  $RP/ColorThemes/orOS Studio.ReaperThemeZip"
echo "  $RP/Scripts/orOS Studio/ (3 actions)"
echo
echo "Next, in REAPER:"
echo "  1. Options > Themes > orOS Studio"
echo "  2. Actions > Show action list > New action > Load ReaScript, pick the three files in Scripts/orOS Studio"
