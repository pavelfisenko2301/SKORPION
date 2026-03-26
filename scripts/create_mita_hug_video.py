#!/usr/bin/env python3
import math
import os
import subprocess
from dataclasses import dataclass

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont


WIDTH = 1280
HEIGHT = 720
FPS = 24
DURATION = 8
TOTAL_FRAMES = FPS * DURATION

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUTPUT_DIR = os.path.join(ROOT, "artifacts", "mita_hug_video")
FRAMES_DIR = os.path.join(OUTPUT_DIR, "frames")
VIDEO_PATH = os.path.join(OUTPUT_DIR, "mita_hug_video.mp4")
POSTER_PATH = os.path.join(OUTPUT_DIR, "poster.png")


def ease_out_cubic(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 1 - pow(1 - t, 3)


def smoothstep(edge0: float, edge1: float, x: float) -> float:
    if edge0 == edge1:
        return 0.0
    t = max(0.0, min(1.0, (x - edge0) / (edge1 - edge0)))
    return t * t * (3 - 2 * t)


def clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        os.path.join(ROOT, "fonts", "sf-pro-text-700.ttf" if bold else "sf-pro-text-400.ttf"),
        os.path.join(ROOT, "fonts", "sf-pro-700.otf" if bold else "sf-pro-600.otf"),
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()


def ensure_dirs() -> None:
    os.makedirs(FRAMES_DIR, exist_ok=True)


def rounded_rectangle(draw: ImageDraw.ImageDraw, box, radius, fill, outline=None, width=1):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def build_background() -> Image.Image:
    img = Image.new("RGBA", (WIDTH, HEIGHT), (241, 236, 229, 255))
    draw = ImageDraw.Draw(img)

    # Ceiling with a warm lamp glow.
    draw.rectangle((0, 0, WIDTH, 245), fill=(237, 230, 219, 255))
    lamp_glow = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    glow_draw = ImageDraw.Draw(lamp_glow)
    for r, alpha in [(180, 24), (130, 36), (85, 60), (42, 120)]:
        glow_draw.ellipse((115 - r, 88 - r, 115 + r, 88 + r), fill=(255, 248, 221, alpha))
    lamp = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    lamp_draw = ImageDraw.Draw(lamp)
    center = (110, 90)
    petals = [
        [(center[0] - 12, center[1] - 2), (center[0] - 86, center[1] - 62), (center[0] - 40, center[1] + 10)],
        [(center[0] - 2, center[1] - 10), (center[0] - 36, center[1] - 78), (center[0] + 14, center[1] - 10)],
        [(center[0] + 12, center[1] - 8), (center[0] + 92, center[1] - 38), (center[0] + 22, center[1] + 12)],
        [(center[0] + 4, center[1] + 6), (center[0] + 80, center[1] + 44), (center[0] + 10, center[1] + 28)],
        [(center[0] - 18, center[1] + 10), (center[0] - 88, center[1] + 52), (center[0] - 22, center[1] + 22)],
    ]
    for polygon in petals:
        lamp_draw.polygon(polygon, fill=(255, 250, 243, 230), outline=(148, 132, 108, 120))
    img = Image.alpha_composite(img, lamp_glow.filter(ImageFilter.GaussianBlur(18)))
    img = Image.alpha_composite(img, lamp)

    # Wallpaper with subtle floral blobs.
    wallpaper = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    wallpaper_draw = ImageDraw.Draw(wallpaper)
    wallpaper_draw.rectangle((285, 240, WIDTH, 505), fill=(237, 238, 236, 255))
    for y in range(250, 505, 68):
        for x in range(305, WIDTH, 74):
            shade = 235 + ((x + y) % 18)
            color = (shade, shade, shade - 3, 122)
            wallpaper_draw.ellipse((x, y, x + 58, y + 32), fill=color)
            wallpaper_draw.ellipse((x + 18, y + 8, x + 66, y + 42), fill=(255, 255, 255, 62))
            wallpaper_draw.pieslice((x - 5, y - 8, x + 60, y + 44), 190, 350, fill=(225, 226, 223, 56))
    img = Image.alpha_composite(img, wallpaper.filter(ImageFilter.GaussianBlur(0.2)))

    # Corner trim and floor.
    draw.line((0, 245, WIDTH, 245), fill=(219, 213, 205, 255), width=3)
    draw.line((0, 392, WIDTH, 245), fill=(224, 221, 214, 255), width=4)
    draw.polygon([(0, 392), (WIDTH, 245), (WIDTH, HEIGHT), (0, HEIGHT)], fill=(211, 199, 181, 255))
    for i in range(-5, 16):
        x0 = 100 + i * 82
        draw.line((x0, HEIGHT, x0 + 250, 400), fill=(188, 179, 162, 110), width=3)
    draw.line((0, 492, WIDTH, 405), fill=(195, 185, 170, 135), width=5)

    # Left wardrobe.
    wardrobe_x = 0
    rounded_rectangle(draw, (wardrobe_x, 320, 334, 575), 12, fill=(247, 246, 243, 255), outline=(206, 204, 201, 255), width=3)
    for panel_x in [92, 182, 272]:
        draw.line((panel_x, 326, panel_x, 570), fill=(210, 208, 205, 255), width=2)
    for handle_x in [82, 172, 262]:
        draw.line((handle_x, 432, handle_x, 496), fill=(32, 32, 32, 255), width=4)

    # Drying rack and hanging clothes.
    rack = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    rack_draw = ImageDraw.Draw(rack)
    rack_draw.line((35, 640, 95, 458), fill=(58, 58, 58, 255), width=6)
    rack_draw.line((95, 458, 208, 458), fill=(58, 58, 58, 255), width=6)
    rack_draw.line((208, 458, 255, 640), fill=(58, 58, 58, 255), width=6)
    rack_draw.line((70, 560, 228, 560), fill=(70, 70, 70, 180), width=4)
    clothes = [
        ((70, 470, 175, 590), (247, 203, 36, 255)),
        ((34, 480, 64, 556), (94, 189, 123, 255)),
        ((224, 478, 252, 560), (244, 112, 37, 255)),
        ((178, 476, 210, 553), (120, 193, 208, 255)),
    ]
    for box, color in clothes:
        x1, y1, x2, y2 = box
        rack_draw.rounded_rectangle(box, radius=6, fill=color)
        rack_draw.line((x1 + 10, y1 - 10, x1 + 10, y1), fill=(120, 120, 120, 255), width=2)
        rack_draw.arc((x1 + 2, y1 - 16, x1 + 18, y1 + 2), 180, 360, fill=(120, 120, 120, 255), width=2)
    img = Image.alpha_composite(img, rack)

    # Drawer cabinet and toys.
    cabinet = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    cab_draw = ImageDraw.Draw(cabinet)
    rounded_rectangle(cab_draw, (404, 356, 545, 620), 7, fill=(74, 58, 53, 255), outline=(32, 24, 22, 255), width=3)
    for y in [425, 493, 561]:
        cab_draw.line((414, y, 535, y), fill=(92, 75, 68, 255), width=2)
        cab_draw.ellipse((472, y - 18, 488, y - 2), fill=(215, 215, 215, 255))
    cab_draw.rectangle((425, 332, 518, 360), fill=(94, 76, 72, 255))
    cab_draw.ellipse((430, 320, 450, 344), fill=(250, 145, 74, 255))
    cab_draw.ellipse((448, 322, 468, 346), fill=(95, 130, 242, 255))
    cab_draw.ellipse((466, 320, 486, 344), fill=(226, 98, 122, 255))
    cab_draw.ellipse((484, 322, 504, 346), fill=(255, 255, 255, 255))
    img = Image.alpha_composite(img, cabinet)

    toy_bag = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    toy_draw = ImageDraw.Draw(toy_bag)
    rounded_rectangle(toy_draw, (548, 485, 612, 596), 10, fill=(240, 238, 240, 255), outline=(196, 189, 190, 255), width=3)
    colors = [(251, 86, 7, 255), (58, 134, 255, 255), (131, 56, 236, 255), (255, 190, 11, 255), (80, 200, 120, 255)]
    coords = [(558, 503), (583, 513), (562, 545), (588, 552), (571, 528)]
    for (x, y), color in zip(coords, colors):
        toy_draw.ellipse((x, y, x + 18, y + 18), fill=color)
    toy_draw.polygon([(550, 485), (565, 450), (582, 485)], fill=(255, 0, 80, 210))
    toy_draw.polygon([(580, 485), (599, 445), (612, 485)], fill=(100, 255, 100, 210))
    img = Image.alpha_composite(img, toy_bag)

    # Right side nightstand.
    rounded_rectangle(draw, (1110, 470, 1240, 660), 8, fill=(189, 155, 121, 255), outline=(146, 116, 92, 255), width=3)
    draw.rectangle((1103, 450, 1247, 474), fill=(212, 184, 151, 255))
    draw.ellipse((1182, 432, 1236, 455), fill=(239, 232, 221, 255), outline=(192, 184, 170, 255))

    # Bed and blanket.
    blanket = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    bdraw = ImageDraw.Draw(blanket)
    blanket_poly = [
        (603, 466), (790, 448), (1042, 458), (1278, 494), (1278, 720),
        (668, 720), (586, 640), (558, 545)
    ]
    bdraw.polygon(blanket_poly, fill=(87, 85, 91, 255))
    for row in range(9):
        for col in range(12):
            cx = 660 + col * 58 + (row % 2) * 14
            cy = 505 + row * 33
            pts = [(cx, cy - 12), (cx + 12, cy), (cx, cy + 12), (cx - 12, cy)]
            bdraw.polygon(pts, fill=(228, 228, 232, 230))
    img = Image.alpha_composite(img, blanket.filter(ImageFilter.GaussianBlur(0.5)))

    yellow_fold = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    ydraw = ImageDraw.Draw(yellow_fold)
    ydraw.polygon([(0, 690), (180, 720), (210, 605), (66, 572)], fill=(234, 205, 95, 255))
    img = Image.alpha_composite(img, yellow_fold)

    corner_clothes = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    cdraw = ImageDraw.Draw(corner_clothes)
    cdraw.polygon([(0, 678), (80, 720), (145, 700), (68, 650)], fill=(236, 238, 239, 255))
    cdraw.polygon([(30, 690), (150, 720), (224, 708), (126, 658)], fill=(84, 81, 84, 255))
    cdraw.polygon([(118, 696), (240, 720), (315, 714), (178, 660)], fill=(218, 194, 170, 255))
    cdraw.polygon([(180, 704), (304, 720), (362, 718), (250, 680)], fill=(130, 145, 124, 255))
    img = Image.alpha_composite(img, corner_clothes)

    return img


def make_child_sprite() -> Image.Image:
    sprite = Image.new("RGBA", (650, 420), (0, 0, 0, 0))
    d = ImageDraw.Draw(sprite)

    # Soft shadow under the child.
    d.ellipse((160, 320, 600, 390), fill=(0, 0, 0, 56))

    # Legs and socks.
    d.ellipse((50, 230, 255, 382), fill=(245, 219, 204, 255))
    d.ellipse((150, 170, 330, 286), fill=(248, 222, 206, 255))
    d.rounded_rectangle((30, 307, 148, 344), 18, fill=(228, 244, 252, 255))
    d.rounded_rectangle((262, 170, 382, 208), 18, fill=(228, 244, 252, 255))

    # Shorts.
    d.rounded_rectangle((175, 175, 360, 285), 30, fill=(25, 31, 51, 255))
    d.rectangle((164, 174, 176, 285), fill=(230, 191, 62, 255))
    d.rectangle((348, 174, 360, 286), fill=(230, 191, 62, 255))
    d.text((200, 194), "SPORT", font=load_font(26, bold=True), fill=(238, 201, 79, 200))

    # Torso / shirt.
    body_color = (35, 37, 44, 255)
    d.rounded_rectangle((250, 70, 486, 235), 35, fill=body_color)
    d.polygon([(250, 86), (222, 132), (252, 182), (275, 155)], fill=body_color)
    d.polygon([(485, 92), (554, 126), (528, 200), (478, 160)], fill=body_color)
    d.rounded_rectangle((218, 116, 290, 168), 26, fill=(48, 188, 170, 255))
    d.rounded_rectangle((492, 110, 570, 165), 26, fill=(182, 190, 198, 255))
    d.polygon([(280, 100), (350, 80), (430, 94), (470, 138), (445, 210), (288, 205), (250, 135)], fill=(44, 44, 54, 255))

    # Geometric print.
    neon = (62, 236, 191, 255)
    cyan = (76, 170, 255, 255)
    silver = (210, 214, 218, 255)
    d.polygon([(298, 108), (360, 97), (395, 130), (375, 185), (314, 182), (282, 145)], outline=neon, fill=(22, 62, 59, 255), width=5)
    d.polygon([(354, 110), (430, 116), (446, 160), (410, 204), (350, 189), (338, 138)], outline=cyan, fill=(26, 46, 66, 255), width=5)
    d.ellipse((319, 118, 348, 145), fill=silver)
    d.ellipse((392, 134, 418, 160), fill=silver)
    d.text((315, 222), "NO GAME", font=load_font(24, bold=True), fill=(230, 241, 241, 220))
    d.text((394, 170), "LEVEL", font=load_font(18, bold=True), fill=(231, 235, 238, 170))

    # Neck, head, ears.
    d.rounded_rectangle((390, 48, 430, 95), 15, fill=(241, 214, 198, 255))
    d.ellipse((346, 10, 505, 145), fill=(246, 221, 205, 255))
    d.ellipse((343, 59, 366, 88), fill=(237, 205, 188, 255))
    d.ellipse((486, 59, 512, 90), fill=(237, 205, 188, 255))

    # Hair.
    hair = Image.new("RGBA", sprite.size, (0, 0, 0, 0))
    hd = ImageDraw.Draw(hair)
    hd.ellipse((345, 0, 507, 108), fill=(130, 92, 66, 255))
    hd.polygon([(371, 22), (446, 12), (501, 63), (490, 103), (452, 76), (372, 74)], fill=(120, 82, 56, 255))
    hd.rounded_rectangle((456, 38, 480, 128), 12, fill=(104, 74, 57, 255))
    sprite = Image.alpha_composite(sprite, hair)
    d = ImageDraw.Draw(sprite)

    # Face.
    d.ellipse((390, 58, 404, 72), fill=(60, 56, 60, 255))
    d.ellipse((438, 56, 452, 70), fill=(60, 56, 60, 255))
    d.arc((404, 72, 442, 94), 10, 170, fill=(189, 93, 99, 255), width=3)
    d.ellipse((377, 72, 389, 79), fill=(244, 176, 182, 180))
    d.ellipse((453, 70, 467, 78), fill=(244, 176, 182, 180))

    # Right arm supporting the body.
    d.polygon([(500, 155), (560, 225), (612, 314), (590, 326), (535, 260), (468, 188)], fill=(244, 219, 202, 255))
    d.ellipse((579, 309, 643, 350), fill=(244, 219, 202, 255))

    return sprite


@dataclass
class CharacterSpec:
    label: str
    shirt: tuple[int, int, int, int]
    hair: tuple[int, int, int, int]
    accent: tuple[int, int, int, int]
    hat: bool = False


CHARACTERS = [
    CharacterSpec("Mita", (247, 172, 191, 255), (117, 61, 77, 255), (255, 238, 168, 255), False),
    CharacterSpec("Kepочка", (135, 189, 255, 255), (103, 84, 60, 255), (39, 73, 143, 255), True),
    CharacterSpec("Крепко", (185, 240, 165, 255), (94, 70, 90, 255), (245, 117, 148, 255), False),
]


def make_character_sprite(spec: CharacterSpec, body_scale: float = 1.0) -> Image.Image:
    w, h = 270, 320
    sprite = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(sprite)

    d.ellipse((75, 250, 200, 304), fill=(0, 0, 0, 40))

    # Legs.
    d.rounded_rectangle((98, 195, 126, 275), 12, fill=(248, 223, 205, 255))
    d.rounded_rectangle((146, 195, 174, 275), 12, fill=(248, 223, 205, 255))
    d.ellipse((85, 262, 136, 286), fill=spec.accent)
    d.ellipse((138, 262, 189, 286), fill=spec.accent)

    # Dress/body.
    body_top = int(95 - 10 * (body_scale - 1))
    body_bottom = int(236 + 12 * (body_scale - 1))
    d.rounded_rectangle((80, body_top, 192, body_bottom), 28, fill=spec.shirt)
    d.polygon([(80, 128), (52, 188), (80, 201), (102, 150)], fill=spec.shirt)
    d.polygon([(192, 126), (226, 188), (198, 205), (166, 146)], fill=spec.shirt)
    d.polygon([(98, body_bottom), (174, body_bottom), (210, 245), (60, 245)], fill=tuple(max(0, c - 20) if i < 3 else c for i, c in enumerate(spec.shirt)))

    # Head and hair.
    d.rounded_rectangle((113, 78, 160, 116), 12, fill=(246, 220, 204, 255))
    d.ellipse((78, 24, 196, 136), fill=(246, 220, 204, 255))
    hair_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    hd = ImageDraw.Draw(hair_layer)
    hd.ellipse((72, 10, 203, 108), fill=spec.hair)
    hd.pieslice((62, 14, 206, 150), 180, 360, fill=spec.hair)
    hd.polygon([(84, 70), (115, 42), (144, 68), (171, 44), (191, 70), (172, 103), (92, 104)], fill=spec.hair)
    hd.rounded_rectangle((64, 72, 86, 166), 10, fill=spec.hair)
    hd.rounded_rectangle((186, 72, 208, 162), 10, fill=spec.hair)
    sprite = Image.alpha_composite(sprite, hair_layer)
    d = ImageDraw.Draw(sprite)

    if spec.hat:
        d.pieslice((92, 4, 190, 74), 180, 360, fill=(32, 44, 86, 255))
        d.rounded_rectangle((90, 34, 194, 54), 8, fill=(50, 66, 120, 255))
        d.polygon([(188, 42), (232, 54), (190, 60)], fill=(50, 66, 120, 255))

    # Face.
    eye = spec.accent
    d.ellipse((108, 72, 120, 84), fill=(60, 58, 63, 255))
    d.ellipse((154, 72, 166, 84), fill=(60, 58, 63, 255))
    d.arc((120, 88, 152, 108), 5, 175, fill=(200, 98, 110, 255), width=3)
    d.ellipse((97, 88, 112, 97), fill=(255, 178, 195, 120))
    d.ellipse((162, 86, 177, 95), fill=(255, 178, 195, 120))
    d.ellipse((112, 74, 117, 79), fill=eye)
    d.ellipse((158, 74, 163, 79), fill=eye)

    # Arms in a hugging-ready pose.
    d.rounded_rectangle((49, 155, 114, 181), 13, fill=(248, 223, 205, 255))
    d.rounded_rectangle((160, 148, 226, 175), 13, fill=(248, 223, 205, 255))
    d.ellipse((42, 160, 72, 188), fill=(248, 223, 205, 255))
    d.ellipse((212, 152, 242, 180), fill=(248, 223, 205, 255))

    return sprite


def draw_heart(canvas: Image.Image, center, size, fill):
    x, y = center
    heart = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(heart)
    r = size // 2
    d.ellipse((x - size, y - size, x, y), fill=fill)
    d.ellipse((x, y - size, x + size, y), fill=fill)
    d.polygon([(x - size - r // 2, y - size // 3), (x + size + r // 2, y - size // 3), (x, y + size + r)], fill=fill)
    heart = heart.filter(ImageFilter.GaussianBlur(1.5))
    canvas.alpha_composite(heart)


def compose_scene(frame_idx: int, background: Image.Image, child: Image.Image, characters: list[Image.Image], real_photo_path: str | None) -> Image.Image:
    t = frame_idx / FPS
    base = background.copy()

    if real_photo_path and os.path.exists(real_photo_path):
        try:
            photo = Image.open(real_photo_path).convert("RGBA")
            photo = fit_cover(photo, (WIDTH, HEIGHT))
            overlay = Image.new("RGBA", (WIDTH, HEIGHT), (255, 255, 255, 0))
            overlay.alpha_composite(photo)
            overlay = overlay.filter(ImageFilter.GaussianBlur(0.25))
            base = Image.blend(base, overlay, 0.82)
        except Exception:
            pass

    # Gentle camera breathing.
    zoom = 1.0 + 0.015 * math.sin(t * 1.7)
    shift_x = int(6 * math.sin(t * 1.2))
    shift_y = int(5 * math.cos(t * 1.4))
    base = base.resize((int(WIDTH * zoom), int(HEIGHT * zoom)), Image.Resampling.LANCZOS)
    left = max(0, (base.width - WIDTH) // 2 + shift_x)
    top = max(0, (base.height - HEIGHT) // 2 + shift_y)
    base = base.crop((left, top, left + WIDTH, top + HEIGHT))

    target = base.copy()

    # Child slightly moves from breathing.
    child_bob = int(5 * math.sin(t * 2.4))
    child_rot = 1.0 * math.sin(t * 2.0)
    child_img = child.rotate(child_rot, resample=Image.Resampling.BICUBIC, expand=True)
    child_pos = (420, 330 + child_bob)
    target.alpha_composite(child_img, child_pos)

    # Animated characters run in and hug.
    shadow = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)

    char_positions = []
    for idx, sprite in enumerate(characters):
        appear = 0.3 + idx * 0.55
        arrive = 2.2 + idx * 0.55
        if t < appear:
            continue

        travel = ease_out_cubic((t - appear) / max(0.001, (arrive - appear)))
        hug = smoothstep(arrive, arrive + 0.8, t)
        bounce = 12 * math.sin((t - appear) * 10.5) * (1 - clamp((t - appear) / 2.0, 0.0, 1.0))
        cuddle = 8 * math.sin((t - arrive) * 6.2) if t > arrive else 0

        start_x = WIDTH + 210 + idx * 120
        final_x = 735 + idx * 80
        x = int(start_x + (final_x - start_x) * travel - hug * (40 + idx * 12))
        y = int(318 + idx * 18 + bounce + cuddle * 0.6)
        scale = 0.9 + 0.1 * travel + 0.03 * math.sin(t * 3.5 + idx)
        char = sprite.resize((int(sprite.width * scale), int(sprite.height * scale)), Image.Resampling.LANCZOS)
        char = char.rotate(-6 + idx * 6 - hug * (7 - idx * 2), resample=Image.Resampling.BICUBIC, expand=True)
        char_positions.append((idx, char, x, y, hug))
        sd.ellipse((x + 35, y + char.height - 28, x + char.width - 15, y + char.height + 14), fill=(0, 0, 0, 40))

    target.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(10)))

    for idx, char, x, y, hug in char_positions:
        target.alpha_composite(char, (x, y))

        # Extended arms overlay to sell the hug.
        if hug > 0.05:
            arm = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
            ad = ImageDraw.Draw(arm)
            arm_color = (248, 223, 205, int(220 * hug))
            anchor_y = y + 122
            anchor_x = x + 30
            ad.rounded_rectangle((anchor_x, anchor_y, anchor_x + 170, anchor_y + 24), 12, fill=arm_color)
            ad.rounded_rectangle((anchor_x + 26, anchor_y + 28, anchor_x + 180, anchor_y + 50), 12, fill=arm_color)
            target.alpha_composite(arm)

    # A soft embrace glow around the child when the group reaches the hug.
    group_hug = smoothstep(2.2, 4.5, t)
    if group_hug > 0:
        glow = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow)
        gd.ellipse((595, 302, 1075, 670), fill=(255, 218, 230, int(42 * group_hug)))
        gd.ellipse((640, 334, 1028, 648), fill=(255, 244, 210, int(52 * group_hug)))
        target = Image.alpha_composite(target, glow.filter(ImageFilter.GaussianBlur(26)))

    # Floating hearts and sparkles.
    for n in range(8):
        offset = (n * 0.47) % 1.0
        progress = (t * 0.23 + offset) % 1.0
        alpha = int(155 * smoothstep(2.0, 3.0, t) * (1 - progress))
        if alpha <= 0:
            continue
        hx = int(770 + math.sin(progress * math.tau * 1.3 + n) * 150 + n * 14)
        hy = int(520 - progress * 300 - (n % 3) * 18)
        size = 12 + (n % 3) * 4
        draw_heart(target, (hx, hy), size, (255, 140 + n * 8, 180 + n * 7, alpha))
        star = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
        sd = ImageDraw.Draw(star)
        sd.line((hx - 6, hy, hx + 6, hy), fill=(255, 255, 255, alpha), width=2)
        sd.line((hx, hy - 6, hx, hy + 6), fill=(255, 255, 255, alpha), width=2)
        target.alpha_composite(star.filter(ImageFilter.GaussianBlur(1)))

    # Caption.
    caption_opacity = int(255 * smoothstep(0.25, 1.0, t) * (1 - smoothstep(7.0, 7.9, t) * 0.4))
    if caption_opacity:
        overlay = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
        od = ImageDraw.Draw(overlay)
        rounded_rectangle(od, (42, 34, 540, 120), 28, fill=(23, 20, 34, int(144 * caption_opacity / 255)))
        title_font = load_font(44, bold=True)
        sub_font = load_font(24)
        od.text((70, 48), "Милая Мита рядом", font=title_font, fill=(255, 242, 245, caption_opacity))
        od.text((72, 92), "Мита, Кепочка и Крепко обнимают своего ребёночка", font=sub_font, fill=(255, 239, 214, int(caption_opacity * 0.92)))
        target = Image.alpha_composite(target, overlay)

    return target


def fit_cover(image: Image.Image, size: tuple[int, int]) -> Image.Image:
    tw, th = size
    scale = max(tw / image.width, th / image.height)
    new_size = (int(image.width * scale), int(image.height * scale))
    image = image.resize(new_size, Image.Resampling.LANCZOS)
    left = max(0, (image.width - tw) // 2)
    top = max(0, (image.height - th) // 2)
    return image.crop((left, top, left + tw, top + th))


def clear_frames_dir() -> None:
    for name in os.listdir(FRAMES_DIR):
        if name.endswith(".png"):
            os.remove(os.path.join(FRAMES_DIR, name))


def render_frames(real_photo_path: str | None) -> None:
    background = build_background()
    child = make_child_sprite()
    characters = [make_character_sprite(spec, body_scale=1.04 if i == 0 else 1.0) for i, spec in enumerate(CHARACTERS)]

    for idx in range(TOTAL_FRAMES):
        frame = compose_scene(idx, background, child, characters, real_photo_path)
        frame.save(os.path.join(FRAMES_DIR, f"frame_{idx:04d}.png"))
        if idx == TOTAL_FRAMES // 2:
            frame.save(POSTER_PATH)


def render_video() -> None:
    cmd = [
        "ffmpeg",
        "-y",
        "-framerate",
        str(FPS),
        "-i",
        os.path.join(FRAMES_DIR, "frame_%04d.png"),
        "-c:v",
        "libx264",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        VIDEO_PATH,
    ]
    subprocess.run(cmd, check=True)


def main() -> None:
    ensure_dirs()
    clear_frames_dir()
    real_photo_path = None
    for candidate in [
        os.path.join(ROOT, "artifacts", "mita_hug_video", "source_photo.jpg"),
        os.path.join(ROOT, "artifacts", "mita_hug_video", "source_photo.png"),
        os.path.join(ROOT, "input_photo.jpg"),
        os.path.join(ROOT, "input_photo.png"),
    ]:
        if os.path.exists(candidate):
            real_photo_path = candidate
            break

    render_frames(real_photo_path)
    render_video()
    print(VIDEO_PATH)


if __name__ == "__main__":
    main()
