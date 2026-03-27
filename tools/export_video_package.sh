#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DEFAULT_OUTPUT="$HOME/Desktop/MiSide_New_Folder"
OUTPUT_DIR="${1:-$DEFAULT_OUTPUT}"

VIDEO_SRC="$ROOT_DIR/assets/video/miside_family_hug_cool.mp4"
GENERATOR_SRC="$ROOT_DIR/tools/generate_miside_hug_video.py"

mkdir -p "$OUTPUT_DIR"

COPIED_VIDEO="NO"
COPIED_GENERATOR="NO"

if [[ -f "$VIDEO_SRC" ]]; then
  cp -f "$VIDEO_SRC" "$OUTPUT_DIR/"
  COPIED_VIDEO="YES"
fi

if [[ -f "$GENERATOR_SRC" ]]; then
  cp -f "$GENERATOR_SRC" "$OUTPUT_DIR/"
  COPIED_GENERATOR="YES"
fi

cat > "$OUTPUT_DIR/README_RU.txt" <<EOF
Готовый комплект MiSide-видео

1) Видео: miside_family_hug_cool.mp4
2) Генератор: generate_miside_hug_video.py

Как вставить фото ребенка:
- поместите фото в assets/img/child_photo.jpg (или .png/.webp)
- запустите: python3 tools/generate_miside_hug_video.py

Без Python:
- можно просто использовать уже готовое видео из этой папки.

Видео скопировано: $COPIED_VIDEO
Скрипт скопирован: $COPIED_GENERATOR
EOF

echo "Exported to: $OUTPUT_DIR"
echo "Video copied: $COPIED_VIDEO"
echo "Generator copied: $COPIED_GENERATOR"
echo "Readme: $OUTPUT_DIR/README_RU.txt"
