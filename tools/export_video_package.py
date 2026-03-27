#!/usr/bin/env python3
from __future__ import annotations

import argparse
import shutil
from pathlib import Path


def default_output_dir() -> Path:
    return Path.home() / "Desktop" / "MiSide_New_Folder"


def copy_if_exists(src: Path, dst: Path) -> bool:
    if not src.exists():
        return False
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)
    return True


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Export generated MiSide-style video into a new folder (Desktop by default)."
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=default_output_dir(),
        help="Destination folder. Default: ~/Desktop/MiSide_New_Folder",
    )
    args = parser.parse_args()

    root = Path(__file__).resolve().parent.parent
    output = args.output.expanduser().resolve()
    output.mkdir(parents=True, exist_ok=True)

    video_src = root / "assets" / "video" / "miside_family_hug_cool.mp4"
    generator_src = root / "tools" / "generate_miside_hug_video.py"

    copied_video = copy_if_exists(video_src, output / video_src.name)
    copied_generator = copy_if_exists(generator_src, output / generator_src.name)

    readme_path = output / "README_RU.txt"
    readme_path.write_text(
        "\n".join(
            [
                "Готовый комплект MiSide-видео",
                "",
                "1) Видео: miside_family_hug_cool.mp4",
                "2) Генератор: generate_miside_hug_video.py",
                "",
                "Как вставить фото ребенка:",
                "- поместите фото в assets/img/child_photo.jpg (или .png/.webp)",
                "- запустите: python3 tools/generate_miside_hug_video.py",
                "",
                "Если нужно снова выгрузить в новую папку:",
                "- запустите: python3 tools/export_video_package.py --output \"<путь_к_папке>\"",
                "",
                f"Видео скопировано: {'ДА' if copied_video else 'НЕТ (файл не найден)'}",
                f"Скрипт скопирован: {'ДА' if copied_generator else 'НЕТ (файл не найден)'}",
            ]
        ),
        encoding="utf-8",
    )

    print(f"Exported to: {output}")
    print(f"Video copied: {copied_video}")
    print(f"Generator copied: {copied_generator}")
    print(f"Readme: {readme_path}")


if __name__ == "__main__":
    main()
