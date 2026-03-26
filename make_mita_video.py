"""
MiSide Mita animation - runs up and hugs the child.
Produces frames/  and then calls ffmpeg to create output_video.mp4
"""

import os
import math
import subprocess
from PIL import Image, ImageDraw, ImageFont

OUTPUT_DIR = "/workspace/frames"
OUTPUT_VIDEO = "/workspace/assets/video/mita_hug.mp4"
W, H = 1080, 1920   # portrait, matches the photo
FPS = 24
TOTAL_SECONDS = 8
TOTAL_FRAMES = FPS * TOTAL_SECONDS

os.makedirs(OUTPUT_DIR, exist_ok=True)

# ── palette ──────────────────────────────────────────────────────────────────
BG          = (245, 230, 220)
SKIN        = (255, 218, 185)
BLUSH       = (255, 160, 160)
HAIR_DARK   = (30,  20,  10)
HAIR_BROWN  = (90,  55,  30)
SHIRT_PINK  = (255, 182, 193)
SKIRT_WHITE = (240, 240, 255)
APRON_WHITE = (255, 255, 255)
STRIPE_PINK = (255, 105, 135)
SOCK_WHITE  = (240, 240, 240)
SHOE_BLACK  = (30,   30,  30)
EYE_CYAN    = (100, 220, 220)
EYE_WHITE_  = (250, 250, 255)
CHEEK_PINK  = (255, 120, 140, 100)

# Hat / cap on Mita
CAP_DARK    = (20,  20,  20)
CAP_BILL    = (25,  25,  25)

# child palette (simple cartoon version of the boy)
CHILD_SKIN  = (255, 205, 170)
CHILD_SHIRT = (40,   80,  40)   # dark game t-shirt
CHILD_SHORTS= (20,   30,  70)   # dark blue shorts
CHILD_HAIR  = (80,   50,  20)


def ease_in_out(t):
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * t


# ── drawing helpers ───────────────────────────────────────────────────────────

def ellipse(draw, cx, cy, rx, ry, fill, outline=None, width=2):
    draw.ellipse([cx - rx, cy - ry, cx + rx, cy + ry],
                 fill=fill, outline=outline, width=width)


def circle(draw, cx, cy, r, fill, outline=None, width=2):
    ellipse(draw, cx, cy, r, r, fill, outline, width)


def rounded_rect(draw, x0, y0, x1, y1, r, fill, outline=None):
    draw.rounded_rectangle([x0, y0, x1, y1], radius=r, fill=fill, outline=outline)


# ── draw child (sitting on bed, right side) ──────────────────────────────────

def draw_child(draw, cx, cy, scale=1.0):
    s = scale

    # torso
    rounded_rect(draw,
                 cx - int(60*s), cy - int(110*s),
                 cx + int(60*s), cy + int(40*s),
                 int(15*s), CHILD_SHIRT)

    # head
    circle(draw, cx, cy - int(140*s), int(55*s), CHILD_SKIN, HAIR_BROWN, 3)

    # hair (short buzz)
    draw.arc([cx - int(55*s), cy - int(195*s),
              cx + int(55*s), cy - int(85*s)],
             start=200, end=340, fill=CHILD_HAIR, width=int(18*s))

    # eyes
    for ex in [-int(18*s), int(18*s)]:
        circle(draw, cx + ex, cy - int(145*s), int(8*s), (40, 40, 40))
        circle(draw, cx + ex + int(2*s), cy - int(147*s), int(2*s), (255, 255, 255))

    # mouth / pout (как на фото)
    draw.arc([cx - int(15*s), cy - int(130*s),
              cx + int(15*s), cy - int(115*s)],
             start=0, end=180, fill=(180, 80, 80), width=int(4*s))

    # shorts
    rounded_rect(draw,
                 cx - int(58*s), cy + int(30*s),
                 cx + int(58*s), cy + int(130*s),
                 int(10*s), CHILD_SHORTS)

    # legs
    for lx in [-int(30*s), int(30*s)]:
        rounded_rect(draw,
                     cx + lx - int(20*s), cy + int(120*s),
                     cx + lx + int(20*s), cy + int(220*s),
                     int(10*s), CHILD_SKIN)

    # arms resting
    for ax, ay in [(-int(80*s), -int(60*s)), (int(80*s), -int(60*s))]:
        rounded_rect(draw,
                     cx + ax - int(18*s), cy + ay,
                     cx + ax + int(18*s), cy + ay + int(90*s),
                     int(9*s), CHILD_SKIN)


# ── draw Mita (anime-style, with cap) ────────────────────────────────────────

def draw_mita(draw, cx, cy, scale=1.0, frame=0, running=False, hugging=False):
    """
    cx, cy = bottom-centre of character
    """
    s = scale
    bob = math.sin(frame * 0.25) * 3 * s if running else 0

    cy_head = cy - int(310*s) + bob

    # skirt
    points = [
        (cx - int(55*s), cy - int(80*s)),
        (cx + int(55*s), cy - int(80*s)),
        (cx + int(75*s), cy),
        (cx - int(75*s), cy),
    ]
    draw.polygon(points, fill=SKIRT_WHITE, outline=STRIPE_PINK)
    for yi in range(3):
        yy = cy - int(60*s) + yi * int(25*s)
        draw.line([(cx - int(55*s), yy), (cx + int(55*s), yy)],
                  fill=STRIPE_PINK, width=int(3*s))

    # apron
    rounded_rect(draw,
                 cx - int(30*s), cy - int(210*s),
                 cx + int(30*s), cy - int(85*s),
                 int(8*s), APRON_WHITE, STRIPE_PINK)

    # body / shirt
    rounded_rect(draw,
                 cx - int(48*s), cy - int(215*s),
                 cx + int(48*s), cy - int(75*s),
                 int(12*s), SHIRT_PINK)

    # collar
    draw.polygon([
        (cx - int(15*s), cy - int(215*s)),
        (cx + int(15*s), cy - int(215*s)),
        (cx, cy - int(185*s)),
    ], fill=APRON_WHITE)

    # socks
    for sx in [-int(25*s), int(25*s)]:
        rounded_rect(draw,
                     cx + sx - int(18*s), cy - int(50*s),
                     cx + sx + int(18*s), cy + int(5*s),
                     int(8*s), SOCK_WHITE)

    # shoes
    for sx in [-int(25*s), int(25*s)]:
        draw.ellipse([cx + sx - int(22*s), cy - int(20*s),
                      cx + sx + int(22*s), cy + int(12*s)],
                     fill=SHOE_BLACK)

    # legs
    if running:
        angle = math.sin(frame * 0.5) * 20
        for i, sx in enumerate([-int(20*s), int(20*s)]):
            off = int(math.sin(frame * 0.5 + i * math.pi) * 25 * s)
            rounded_rect(draw,
                         cx + sx - int(14*s), cy - int(75*s) + off,
                         cx + sx + int(14*s), cy - int(10*s) + off,
                         int(7*s), SKIN)
    else:
        for sx in [-int(20*s), int(20*s)]:
            rounded_rect(draw,
                         cx + sx - int(14*s), cy - int(75*s),
                         cx + sx + int(14*s), cy - int(10*s),
                         int(7*s), SKIN)

    # arms
    if hugging:
        # hugging arms stretch outward toward child
        # left arm curves up-right
        for step in range(8):
            t = step / 7
            ax = int(lerp(-int(48*s), int(160*s), t))
            ay = int(lerp(cy - int(180*s), cy - int(250*s), abs(t - 0.5) * 0.5))
            r = max(1, int(14*s * (1 - t * 0.3)))
            circle(draw, cx + ax, ay, r, SKIN)
        # right arm curves up-left
        for step in range(8):
            t = step / 7
            ax = int(lerp(int(48*s), -int(80*s), t))
            ay = int(lerp(cy - int(180*s), cy - int(250*s), abs(t - 0.5) * 0.5))
            r = max(1, int(14*s * (1 - t * 0.3)))
            circle(draw, cx + ax, ay, r, SKIN)
    else:
        # normal swinging arms
        swing = math.sin(frame * 0.5) * int(20*s) if running else 0
        for i, (sx, sign) in enumerate([(-int(60*s), 1), (int(60*s), -1)]):
            arm_swing = int(swing * sign)
            rounded_rect(draw,
                         cx + sx - int(12*s), cy - int(200*s) + arm_swing,
                         cx + sx + int(12*s), cy - int(120*s) + arm_swing,
                         int(6*s), SKIN)

    # neck
    rounded_rect(draw,
                 cx - int(14*s), cy_head - int(30*s),
                 cx + int(14*s), cy_head + int(20*s),
                 int(7*s), SKIN)

    # head
    ellipse(draw, cx, cy_head, int(52*s), int(58*s), SKIN, HAIR_DARK, 2)

    # hair back (dark)
    draw.arc([cx - int(55*s), cy_head - int(65*s),
              cx + int(55*s), cy_head + int(65*s)],
             start=200, end=340, fill=HAIR_DARK, width=int(28*s))

    # twin-tails (long pigtails)
    for sign, side in [(-1, "left"), (1, "right")]:
        bx = cx + sign * int(50*s)
        # tail curves down and out
        pts = []
        for tt in range(12):
            t2 = tt / 11
            px = bx + sign * int(t2 * 60 * s)
            py = cy_head + int(t2 * 100 * s) - int(t2 * (1-t2) * 40 * s)
            pts.append((int(px), int(py)))
        if len(pts) >= 2:
            draw.line(pts, fill=HAIR_DARK, width=max(1, int(12*s)))

    # fringe
    for fx in range(-int(45*s), int(46*s), int(18*s)):
        draw.arc([cx + fx - int(12*s), cy_head - int(68*s),
                  cx + fx + int(12*s), cy_head - int(38*s)],
                 start=180, end=360, fill=HAIR_DARK, width=max(1, int(10*s)))

    # cap (dark beret/cap from MiSide)
    # cap body
    draw.arc([cx - int(45*s), cy_head - int(72*s),
              cx + int(45*s), cy_head - int(10*s)],
             start=190, end=350, fill=CAP_DARK, width=int(25*s))
    # cap bill
    draw.ellipse([cx - int(45*s), cy_head - int(45*s),
                  cx + int(10*s), cy_head - int(22*s)],
                 fill=CAP_BILL)

    # eyes
    for ex in [-int(18*s), int(18*s)]:
        # white
        ellipse(draw, cx + ex, cy_head, int(12*s), int(14*s), EYE_WHITE_)
        # iris
        ellipse(draw, cx + ex, cy_head + int(2*s), int(8*s), int(9*s), EYE_CYAN)
        # pupil
        circle(draw, cx + ex, cy_head + int(2*s), int(4*s), (20, 20, 60))
        # shine
        circle(draw, cx + ex + int(4*s), cy_head - int(2*s), int(2*s), (255, 255, 255))

    # blush
    for bx in [-int(30*s), int(30*s)]:
        ellipse(draw, cx + bx, cy_head + int(18*s), int(14*s), int(8*s),
                (255, 150, 150, 80))

    # smile
    draw.arc([cx - int(20*s), cy_head + int(18*s),
              cx + int(20*s), cy_head + int(38*s)],
             start=0, end=180, fill=(200, 60, 80), width=max(1, int(4*s)))

    # tiny cat ear-like bumps on cap
    for sign in [-1, 1]:
        ex2 = cx + sign * int(30*s)
        ey2 = cy_head - int(65*s)
        draw.polygon([
            (ex2 - int(8*s), ey2),
            (ex2 + int(8*s), ey2),
            (ex2, ey2 - int(15*s)),
        ], fill=CAP_DARK)


# ── draw hearts ──────────────────────────────────────────────────────────────

def draw_heart(draw, cx, cy, size, color=(255, 80, 120), alpha=255):
    s = size
    pts = []
    for angle in range(361):
        a = math.radians(angle)
        x = 16 * math.sin(a) ** 3
        y = -(13 * math.cos(a) - 5 * math.cos(2*a) - 2 * math.cos(3*a) - math.cos(4*a))
        pts.append((cx + int(x * s * 0.06), cy + int(y * s * 0.06)))
    if len(pts) >= 3:
        draw.polygon(pts, fill=color)


# ── draw sparkles ─────────────────────────────────────────────────────────────

def draw_sparkle(draw, cx, cy, size, frame):
    r = size
    for i in range(8):
        angle = math.radians(i * 45 + frame * 3)
        x1, y1 = cx + math.cos(angle) * r * 0.3, cy + math.sin(angle) * r * 0.3
        x2, y2 = cx + math.cos(angle) * r, cy + math.sin(angle) * r
        draw.line([(int(x1), int(y1)), (int(x2), int(y2))],
                  fill=(255, 220, 50), width=max(1, int(r * 0.15)))


# ── draw background (cozy bedroom) ───────────────────────────────────────────

def draw_background(draw, frame):
    # wall
    draw.rectangle([0, 0, W, H], fill=(230, 220, 210))

    # textured wall (wavy pattern like the photo)
    for row in range(0, H // 2, 40):
        for col in range(0, W, 50):
            off = math.sin(row * 0.1 + col * 0.1 + frame * 0.02) * 5
            draw.ellipse([col - 22, row - 22 + off, col + 22, row + 22 + off],
                         fill=(220, 210, 200), outline=(200, 190, 185), width=1)

    # floor
    draw.rectangle([0, H * 2 // 3, W, H], fill=(200, 180, 150))
    # floor planks
    for y in range(H * 2 // 3, H, 30):
        draw.line([(0, y), (W, y)], fill=(180, 160, 130), width=2)
    for x in range(0, W, 120):
        draw.line([(x, H * 2 // 3), (x, H)], fill=(180, 160, 130), width=1)

    # bed (right side of scene)
    bed_x = W // 2 + 20
    bed_top = H * 2 // 3 - 60
    # mattress
    rounded_rect(draw, bed_x - 10, bed_top, W + 10, H - 20, 20, (180, 180, 200))
    # blanket with stars
    rounded_rect(draw, bed_x, bed_top + 20, W + 10, H - 20, 15, (80, 90, 120))
    for sy in range(bed_top + 40, H - 20, 60):
        for sx in range(bed_x + 30, W, 70):
            draw_star(draw, sx, sy, 10, (200, 210, 230))

    # pillow
    rounded_rect(draw, bed_x + 20, bed_top - 30, W - 30, bed_top + 80, 20, (230, 225, 240))

    # ceiling lamp (lotus shape like in the photo)
    lx, ly = W // 3, 60
    for i in range(8):
        a = math.radians(i * 45)
        px, py = lx + math.cos(a) * 55, ly + math.sin(a) * 25
        ellipse(draw, int(px), int(py), 22, 12, (255, 255, 240))
    circle(draw, lx, ly, 18, (255, 255, 200))
    # glow
    for gr in range(80, 0, -20):
        draw.ellipse([lx - gr, ly - gr//2, lx + gr, ly + gr//2],
                     fill=(255, 255, 200, 10))

    # dresser (dark, like in the photo)
    rounded_rect(draw, W // 3 - 80, H // 2 - 60, W // 3 + 80, H * 2 // 3 + 20, 8, (50, 40, 30))
    for di in range(3):
        yy = H // 2 - 40 + di * 50
        rounded_rect(draw, W // 3 - 60, yy, W // 3 + 60, yy + 38, 5, (60, 50, 38), (80, 65, 50))


def draw_star(draw, cx, cy, size, color):
    pts = []
    for i in range(10):
        angle = math.radians(i * 36 - 90)
        r = size if i % 2 == 0 else size // 2
        pts.append((cx + math.cos(angle) * r, cy + math.sin(angle) * r))
    draw.polygon(pts, fill=color)


# ── main render loop ──────────────────────────────────────────────────────────

CHILD_X = W * 3 // 4
CHILD_Y = H * 2 // 3 + 100

# Mita runs from left, stops at child, hugs
MITA_START_X = -120
MITA_END_X   = CHILD_X - 160
MITA_Y       = H * 2 // 3 + 50

# Phase timing (in frames)
PHASE_RUN_END   = int(TOTAL_FRAMES * 0.45)   # running phase ends
PHASE_HUG_START = int(TOTAL_FRAMES * 0.50)   # hug begins
PHASE_HUG_END   = TOTAL_FRAMES                # video ends


print(f"Rendering {TOTAL_FRAMES} frames at {FPS} fps…")

for f in range(TOTAL_FRAMES):
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img, "RGBA")

    draw_background(draw, f)

    # determine Mita state
    if f < PHASE_RUN_END:
        t = ease_in_out(f / PHASE_RUN_END)
        mita_x = int(lerp(MITA_START_X, MITA_END_X, t))
        mita_y = MITA_Y
        running = True
        hugging = False
        mita_scale = 1.0
    elif f < PHASE_HUG_START:
        mita_x = MITA_END_X
        mita_y = MITA_Y
        running = False
        hugging = False
        mita_scale = 1.0
    else:
        mita_x = MITA_END_X
        mita_y = MITA_Y
        running = False
        hugging = True
        mita_scale = 1.0

    # draw child
    draw_child(draw, CHILD_X, CHILD_Y, scale=1.15)

    # draw Mita
    draw_mita(draw, mita_x, mita_y, scale=1.0, frame=f,
              running=running, hugging=hugging)

    # hearts during hug
    if hugging:
        hug_t = (f - PHASE_HUG_START) / max(1, TOTAL_FRAMES - PHASE_HUG_START)
        for hi in range(5):
            hx = int(lerp(mita_x - 80, mita_x + 80, (hi / 4)))
            hy = MITA_Y - 400 - int(hug_t * 120) - hi * 30
            alpha = int(lerp(255, 0, hug_t))
            hs = int(lerp(8, 18, hi / 4))
            draw_heart(draw, hx, hy, hs)

        # sparkles around them
        for si in range(6):
            a = math.radians(si * 60 + f * 4)
            sx2 = int(lerp(mita_x, CHILD_X, 0.5) + math.cos(a) * 120)
            sy2 = int(MITA_Y - 200 + math.sin(a) * 80)
            draw_sparkle(draw, sx2, sy2, 20, f)

    # title text
    try:
        font_big   = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 42)
        font_small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 28)
    except Exception:
        font_big   = ImageFont.load_default()
        font_small = font_big

    if f < PHASE_HUG_START:
        msg = "Мита бежит к тебе! 💕"
    else:
        msg = "Мита обнимает тебя крепко! 🤗"

    # shadow
    draw.text((W//2 - 1 + 2, 45 + 2), msg, font=font_big, fill=(0,0,0,120), anchor="mm")
    draw.text((W//2 - 1, 45), msg, font=font_big, fill=(255, 80, 150), anchor="mm")

    # save
    img.save(os.path.join(OUTPUT_DIR, f"frame_{f:04d}.png"))
    if f % (FPS * 2) == 0:
        print(f"  frame {f}/{TOTAL_FRAMES}")

print("Frames done. Encoding video…")

cmd = [
    "ffmpeg", "-y",
    "-framerate", str(FPS),
    "-i", os.path.join(OUTPUT_DIR, "frame_%04d.png"),
    "-c:v", "libx264",
    "-pix_fmt", "yuv420p",
    "-crf", "20",
    "-preset", "fast",
    OUTPUT_VIDEO
]
result = subprocess.run(cmd, capture_output=True, text=True)
if result.returncode != 0:
    print("ffmpeg error:", result.stderr[-2000:])
else:
    print(f"Video saved to {OUTPUT_VIDEO}")
