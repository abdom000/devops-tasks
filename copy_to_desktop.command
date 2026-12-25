#!/bin/bash
set -euo pipefail
SOURCE_DIR="$(cd "$(dirname "$0")" && pwd)"
DEST_DIR="$HOME/Desktop/Tasks for the DevOps"
mkdir -p "$DEST_DIR"
/usr/bin/ditto "$SOURCE_DIR" "$DEST_DIR"
echo "Copied assignment workspace to: $DEST_DIR"
read -r -p "Press Enter to close..." _
