#!/usr/bin/env bash
# Prints one of the editor snippets in this folder with its track constants, ready for the execute_code tool of
# MCP for Unity (C# method body, codedom compiler) in the open mod project.
# Usage: Source/unity/compose.sh <track> <prefix> <snippet> > /tmp/snippet.cs
#   Source/unity/compose.sh alpine_pass AL assets > /tmp/al_assets.cs
# The snippets read Source/blender/<track>_layout.json and Source/blender/report.json relative to the project folder.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
printf 'const string Track = "%s";\nconst string P = "%s";\n' "$1" "$2"
cat "$here/$3.cs.txt"
