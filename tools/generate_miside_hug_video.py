#!/usr/bin/env python3
from __future__ import annotations

import math
import random
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

WIDTH = 1280
HEIGHT = 720
FPS = 30
DURATION = 10
TOTAL_FRAMES = FPS * DURATION

ROOT = Path(__file__).resolve().parent.parent
ASSETS_IMG = ROOT / "assets" / "img"
ASSETS_VIDEO = ROOT / "assets" / "video"
FRAMES_DIR = ROOT / ".tmp_miside_frames"
OUTPUT_VIDEO = ASSETS_VIDEO / "miside_family_hug_cool.mp4"


def clamp(v: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, v))


def ease_out_cubic(t: float) -> float:
    t = clamp(t, 0.0, 1.0)
    return 1 - (1 - t) ** 3


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def find_child_photo() -> Path | None:
    candidates = sorted(ASSETS_IMG.glob("child_photo.*"))
    if candidates:
        return candidates[0]

    alternatives = sorted(ASSETS_IMG.glob("*child*.*"))
    for item in alternatives:
        if item.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}:
            return item
    return None


def build_sky_layer(frame_idx: int) -> Image.Image:
    img = Image.new("RGB", (WIDTH, HEIGHT), "#101a38")
    draw = ImageDraw.Draw(img)

    for y in range(HEIGHT):
        t = y / HEIGHT
        r = int(lerp(18, 44, t))
        g = int(lerp(28, 79, t))
        b = int(lerp(60, 130, t))
        draw.line((0, y, WIDTH, y), fill=(r, g, b))

    cx = WIDTH * 0.6 + math.sin(frame_idx * 0.04) * 40
    cy = HEIGHT * 0.2 + math.cos(frame_idx * 0.05) * 20
    glow = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(glow)
    for rad, alpha in [(240, 40), (180, 80), (120, 120)]:
        gdraw.ellipse((cx - rad, cy - rad, cx + rad, cy + rad), fill=(255, 200, 220, alpha))
    img = Image.alpha_composite(img.convert("RGBA"), glow).convert("RGB")

    ground_h = int(HEIGHT * 0.23)
    draw = ImageDraw.Draw(img)
    draw.rectangle((0, HEIGHT - ground_h, WIDTH, HEIGHT), fill=(44, 110, 67))
    draw.ellipse((-140, HEIGHT - ground_h - 60, 500, HEIGHT + 180), fill=(56, 142, 82))
    draw.ellipse((WIDTH - 470, HEIGHT - ground_h - 50, WIDTH + 170, HEIGHT + 180), fill=(52, 134, 77))
    return img


def soft_shadow(canvas: Image.Image, x: float, y: float, sx: int, sy: int) -> None:
    layer = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    draw.ellipse((x - sx, y - sy, x + sx, y + sy), fill=(20, 20, 25, 80))
    layer = layer.filter(ImageFilter.GaussianBlur(8))
    canvas.alpha_composite(layer)


def draw_character(
    canvas: Image.Image,
    x: float,
    y: float,
    scale: float,
    main_color: tuple[int, int, int],
    accent_color: tuple[int, int, int],
    run_phase: float,
    hat: bool,
    hug_angle: float | None = None,
    title: str | None = None,
) -> None:
    draw = ImageDraw.Draw(canvas)
    leg_shift = math.sin(run_phase) * 8 * scale if hug_angle is None else 0
    arm_shift = math.cos(run_phase * 1.3) * 6 * scale if hug_angle is None else 0

    body_w = 80 * scale
    body_h = 120 * scale
    head_r = 42 * scale

    soft_shadow(canvas, x, y + 95 * scale, int(56 * scale), int(16 * scale))

    # legs
    draw.rounded_rectangle(
        (x - 30 * scale + leg_shift, y + 40 * scale, x - 12 * scale + leg_shift, y + 100 * scale),
        radius=int(8 * scale),
        fill=(40, 40, 50),
    )
    draw.rounded_rectangle(
        (x + 12 * scale - leg_shift, y + 40 * scale, x + 30 * scale - leg_shift, y + 100 * scale),
        radius=int(8 * scale),
        fill=(40, 40, 50),
    )

    # dress
    draw.rounded_rectangle(
        (x - body_w / 2, y - body_h / 2, x + body_w / 2, y + body_h / 2),
        radius=int(24 * scale),
        fill=main_color,
        outline=(255, 255, 255, 120),
        width=max(1, int(2 * scale)),
    )

    # arms
    if hug_angle is None:
        draw.rounded_rectangle(
            (x - body_w / 2 - 16 * scale, y - 20 * scale + arm_shift, x - body_w / 2 + 20 * scale, y + 14 * scale + arm_shift),
            radius=int(10 * scale),
            fill=accent_color,
        )
        draw.rounded_rectangle(
            (x + body_w / 2 - 20 * scale, y - 20 * scale - arm_shift, x + body_w / 2 + 16 * scale, y + 14 * scale - arm_shift),
            radius=int(10 * scale),
            fill=accent_color,
        )
    else:
        reach = 56 * scale
        a1 = hug_angle
        a2 = hug_angle + math.pi * 0.15
        draw.line(
            (
                x - body_w * 0.3,
                y - 12 * scale,
                x + math.cos(a1) * reach,
                y + math.sin(a1) * reach,
            ),
            fill=accent_color,
            width=max(3, int(10 * scale)),
            joint="curve",
        )
        draw.line(
            (
                x + body_w * 0.3,
                y - 8 * scale,
                x + math.cos(a2) * reach,
                y + math.sin(a2) * reach,
            ),
            fill=accent_color,
            width=max(3, int(10 * scale)),
            joint="curve",
        )

    # head + hair
    hx = x
    hy = y - body_h / 2 - head_r + 8 * scale
    draw.ellipse((hx - head_r - 6 * scale, hy - head_r - 8 * scale, hx + head_r + 6 * scale, hy + head_r + 10 * scale), fill=(35, 25, 45))
    draw.ellipse((hx - head_r, hy - head_r, hx + head_r, hy + head_r), fill=(255, 225, 214))

    # face
    eye_dx = 14 * scale
    eye_y = hy - 4 * scale
    draw.ellipse((hx - eye_dx - 4 * scale, eye_y - 3 * scale, hx - eye_dx + 4 * scale, eye_y + 4 * scale), fill=(25, 25, 40))
    draw.ellipse((hx + eye_dx - 4 * scale, eye_y - 3 * scale, hx + eye_dx + 4 * scale, eye_y + 4 * scale), fill=(25, 25, 40))
    draw.arc((hx - 10 * scale, hy + 5 * scale, hx + 10 * scale, hy + 18 * scale), start=15, end=170, fill=(220, 80, 110), width=max(1, int(2 * scale)))

    # ribbon or hat
    if hat:
        draw.rectangle((hx - 24 * scale, hy - head_r - 10 * scale, hx + 24 * scale, hy - head_r + 2 * scale), fill=(55, 70, 120))
        draw.ellipse((hx - 30 * scale, hy - head_r - 18 * scale, hx + 30 * scale, hy - head_r - 3 * scale), fill=(68, 88, 146))
    else:
        draw.polygon(
            [
                (hx - 20 * scale, hy - head_r + 5 * scale),
                (hx - 4 * scale, hy - head_r - 18 * scale),
                (hx + 12 * scale, hy - head_r + 5 * scale),
            ],
            fill=(255, 160, 196),
        )

    if title:
        font = ImageFont.load_default()
        tw = int(len(title) * 7 * scale)
        draw.rounded_rectangle(
            (x - tw / 2 - 8, y - 145 * scale, x + tw / 2 + 8, y - 122 * scale),
            radius=8,
            fill=(255, 255, 255, 120),
        )
        draw.text((x - tw / 2, y - 140 * scale), title, font=font, fill=(30, 20, 48))


def draw_child(canvas: Image.Image, x: float, y: float, scale: float, child_photo: Image.Image | None) -> None:
    draw = ImageDraw.Draw(canvas)
    soft_shadow(canvas, x, y + 105 * scale, int(62 * scale), int(18 * scale))

    body_w = 120 * scale
    body_h = 140 * scale
    draw.rounded_rectangle(
        (x - body_w / 2, y - body_h / 2, x + body_w / 2, y + body_h / 2),
        radius=int(28 * scale),
        fill=(115, 160, 255),
        outline=(255, 255, 255, 120),
        width=max(1, int(2 * scale)),
    )

    draw.rounded_rectangle(
        (x - 70 * scale, y - 6 * scale, x - 42 * scale, y + 44 * scale),
        radius=int(10 * scale),
        fill=(80, 120, 215),
    )
    draw.rounded_rectangle(
        (x + 42 * scale, y - 6 * scale, x + 70 * scale, y + 44 * scale),
        radius=int(10 * scale),
        fill=(80, 120, 215),
    )

    # head / photo medallion
    if child_photo is not None:
        photo_size = int(110 * scale)
        photo = child_photo.resize((photo_size, photo_size), Image.Resampling.LANCZOS)
        mask = Image.new("L", (photo_size, photo_size), 0)
        mdraw = ImageDraw.Draw(mask)
        mdraw.ellipse((0, 0, photo_size - 1, photo_size - 1), fill=255)
        framed = Image.new("RGBA", (photo_size + 12, photo_size + 12), (0, 0, 0, 0))
        fdraw = ImageDraw.Draw(framed)
        fdraw.ellipse((0, 0, photo_size + 11, photo_size + 11), fill=(255, 255, 255, 245))
        framed.paste(photo.convert("RGBA"), (6, 6), mask)
        canvas.alpha_composite(framed, (int(x - framed.width / 2), int(y - body_h / 2 - framed.height + 20 * scale)))
    else:
        hr = 52 * scale
        hy = y - body_h / 2 - 34 * scale
        draw.ellipse((x - hr, hy - hr, x + hr, hy + hr), fill=(255, 226, 211))
        draw.ellipse((x - hr - 2 * scale, hy - hr - 14 * scale, x + hr + 2 * scale, hy + hr - 14 * scale), fill=(90, 55, 35))
        draw.ellipse((x - 18 * scale, hy - 5 * scale, x - 8 * scale, hy + 5 * scale), fill=(30, 30, 35))
        draw.ellipse((x + 8 * scale, hy - 5 * scale, x + 18 * scale, hy + 5 * scale), fill=(30, 30, 35))
        draw.arc((x - 16 * scale, hy + 8 * scale, x + 16 * scale, hy + 28 * scale), start=12, end=170, fill=(220, 80, 110), width=max(1, int(2 * scale)))

    draw.rounded_rectangle(
        (x - 48 * scale, y + body_h / 2 - 26 * scale, x + 48 * scale, y + body_h / 2 + 3 * scale),
        radius=int(10 * scale),
        fill=(235, 245, 255),
    )


def add_particles(canvas: Image.Image, frame_idx: int, power: float) -> None:
    random.seed(2024 + frame_idx)
    draw = ImageDraw.Draw(canvas)
    count = int(20 * power)
    for _ in range(count):
        x = random.randint(220, WIDTH - 220)
        y = random.randint(70, HEIGHT - 140)
        size = random.randint(2, 5)
        alpha = random.randint(80, 180)
        draw.ellipse((x - size, y - size, x + size, y + size), fill=(255, 240, 180, alpha))


def add_hearts(canvas: Image.Image, frame_idx: int, center_x: float, center_y: float, intensity: float) -> None:
    draw = ImageDraw.Draw(canvas)
    hearts = int(8 + 14 * intensity)
    for i in range(hearts):
        phase = frame_idx * 0.06 + i * 0.55
        radius = 70 + (i % 6) * 24
        x = center_x + math.cos(phase) * radius
        y = center_y - 40 + math.sin(phase * 1.3) * 28 - i * 1.5
        s = 8 + (i % 5) * 2
        color = (255, 120 + (i % 3) * 20, 170 + (i % 4) * 10, 180)
        draw.polygon(
            [
                (x, y + s),
                (x - s, y),
                (x - s * 0.6, y - s),
                (x, y - s * 0.4),
                (x + s * 0.6, y - s),
                (x + s, y),
            ],
            fill=color,
        )


def load_child_photo_circle() -> Image.Image | None:
    path = find_child_photo()
    if path is None:
        return None
    img = Image.open(path).convert("RGB")
    img = ImageOps.fit(img, (512, 512), Image.Resampling.LANCZOS)
    return img


def render_video() -> None:
    ASSETS_VIDEO.mkdir(parents=True, exist_ok=True)
    FRAMES_DIR.mkdir(parents=True, exist_ok=True)

    for old in FRAMES_DIR.glob("frame_*.png"):
        old.unlink()

    child_photo = load_child_photo_circle()
    font = ImageFont.load_default()

    for frame_idx in range(TOTAL_FRAMES):
        t = frame_idx / FPS
        canvas = build_sky_layer(frame_idx).convert("RGBA")
        center_x = WIDTH / 2
        center_y = HEIGHT * 0.68

        run_start = 1.0
        run_end = 4.8
        hug_start = 5.0

        child_bob = math.sin(frame_idx * 0.11) * 3
        draw_child(canvas, center_x, center_y + child_bob, 1.0, child_photo)

        # Character trajectories
        p = ease_out_cubic((t - run_start) / (run_end - run_start))
        p = clamp(p, 0.0, 1.0)

        left_x = lerp(-220, center_x - 150, p)
        right_x = lerp(WIDTH + 240, center_x + 155, p)
        top_x = lerp(center_x, center_x, p)
        top_y = lerp(-120, center_y - 170, p)

        hug_mix = clamp((t - hug_start) / 1.2, 0.0, 1.0)
        pulse = 1.0 + 0.03 * math.sin(frame_idx * 0.22)

        # Move closer in hug phase
        left_x = lerp(left_x, center_x - 95, hug_mix)
        right_x = lerp(right_x, center_x + 95, hug_mix)
        top_y = lerp(top_y, center_y - 145, hug_mix)
        top_x = lerp(top_x, center_x, hug_mix)

        left_y = center_y - 20 + math.sin(frame_idx * 0.23) * (8 * (1 - hug_mix))
        right_y = center_y - 22 + math.sin(frame_idx * 0.21 + 1.3) * (8 * (1 - hug_mix))

        draw_character(
            canvas,
            left_x,
            left_y,
            0.95 * pulse,
            main_color=(255, 141, 180),
            accent_color=(255, 176, 201),
            run_phase=frame_idx * 0.5,
            hat=False,
            hug_angle=-0.2 if hug_mix > 0 else None,
            title="Милая Мита",
        )
        draw_character(
            canvas,
            right_x,
            right_y,
            0.95 * pulse,
            main_color=(151, 136, 255),
            accent_color=(178, 168, 255),
            run_phase=frame_idx * 0.5 + math.pi,
            hat=True,
            hug_angle=math.pi + 0.2 if hug_mix > 0 else None,
            title="Мита Кепочка",
        )
        draw_character(
            canvas,
            top_x,
            top_y,
            0.88 * pulse,
            main_color=(255, 185, 118),
            accent_color=(255, 207, 158),
            run_phase=frame_idx * 0.6 + 1.4,
            hat=False,
            hug_angle=math.pi / 2 if hug_mix > 0 else None,
            title="Мита Крепко",
        )

        add_particles(canvas, frame_idx, 0.6 + 0.4 * hug_mix)
        if hug_mix > 0:
            add_hearts(canvas, frame_idx, center_x, center_y - 38, hug_mix)

        draw = ImageDraw.Draw(canvas)
        if t < 1.6:
            alpha = int(255 * (1.0 - t / 1.6))
            draw.rounded_rectangle((280, 72, WIDTH - 280, 150), radius=18, fill=(20, 18, 35, alpha))
            draw.text((320, 101), "Миты бегут к своему ребёночку...", font=font, fill=(255, 230, 240, alpha))
        elif t > 5.0:
            a = int(190 + 55 * math.sin(frame_idx * 0.18))
            draw.rounded_rectangle((332, 72, WIDTH - 332, 150), radius=18, fill=(28, 18, 40, 180))
            draw.text((355, 101), "Крепкие объятия и море любви!", font=font, fill=(255, 220, 234, a))

        out_path = FRAMES_DIR / f"frame_{frame_idx:04d}.png"
        canvas.convert("RGB").save(out_path, quality=95)

    cmd = [
        "ffmpeg",
        "-y",
        "-framerate",
        str(FPS),
        "-i",
        str(FRAMES_DIR / "frame_%04d.png"),
        "-c:v",
        "libx264",
        "-pix_fmt",
        "yuv420p",
        "-crf",
        "17",
        "-movflags",
        "+faststart",
        str(OUTPUT_VIDEO),
    ]
    subprocess.run(cmd, check=True)


if __name__ == "__main__":
    render_video()
    print(f"Done: {OUTPUT_VIDEO}")
