#!/usr/bin/env bash
# Put one finished Short on the "shorts-drop" branch (replacing the previous one, so the repository
# does not grow) and print its public download link for vidIQ to import.
#   bash tools/shorts/drop_video.sh /path/to/slug.mp4
set -euo pipefail
VID="$1"; NAME="$(basename "$VID")"
REPO="https://github.com/brightmindkids/brightmindkids.github.io"
TMP="$(mktemp -d)"
cp "$VID" "$TMP/$NAME"
cd "$TMP"
git init -q
git checkout -q --orphan shorts-drop
git add "$NAME"
git -c user.name="Bright Mind Kids" -c user.email="brightmindkids@users.noreply.github.com" commit -qm "Short: $NAME"
git push -q -f "$REPO" shorts-drop
echo "https://raw.githubusercontent.com/brightmindkids/brightmindkids.github.io/shorts-drop/$NAME"
