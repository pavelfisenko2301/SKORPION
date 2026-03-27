@echo off
setlocal enabledelayedexpansion

set "ROOT_DIR=%~dp0.."
set "DEFAULT_OUTPUT=%USERPROFILE%\Desktop\MiSide_New_Folder"
set "OUTPUT_DIR=%DEFAULT_OUTPUT%"

if not "%~1"=="" (
  set "OUTPUT_DIR=%~1"
)

set "VIDEO_SRC=%ROOT_DIR%\assets\video\miside_family_hug_cool.mp4"
set "GENERATOR_SRC=%ROOT_DIR%\tools\generate_miside_hug_video.py"

if not exist "%OUTPUT_DIR%" mkdir "%OUTPUT_DIR%"

set "COPIED_VIDEO=NO"
set "COPIED_GENERATOR=NO"

if exist "%VIDEO_SRC%" (
  copy /Y "%VIDEO_SRC%" "%OUTPUT_DIR%\" >nul
  set "COPIED_VIDEO=YES"
)

if exist "%GENERATOR_SRC%" (
  copy /Y "%GENERATOR_SRC%" "%OUTPUT_DIR%\" >nul
  set "COPIED_GENERATOR=YES"
)

(
echo Готовый комплект MiSide-видео
echo.
echo 1^) Видео: miside_family_hug_cool.mp4
echo 2^) Генератор: generate_miside_hug_video.py
echo.
echo Как вставить фото ребенка:
echo - поместите фото в assets/img/child_photo.jpg ^(или .png/.webp^)
echo - запустите: python3 tools/generate_miside_hug_video.py
echo.
echo Без Python:
echo - можно просто использовать уже готовое видео из этой папки.
echo.
echo Видео скопировано: !COPIED_VIDEO!
echo Скрипт скопирован: !COPIED_GENERATOR!
) > "%OUTPUT_DIR%\README_RU.txt"

echo Exported to: %OUTPUT_DIR%
echo Video copied: %COPIED_VIDEO%
echo Generator copied: %COPIED_GENERATOR%
echo Readme: %OUTPUT_DIR%\README_RU.txt

endlocal
