import json, math, os, subprocess, textwrap
import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(OUT_DIR)
FFMPEG = r"C:\Program Files\BlueStacks_nxt\ffmpeg.exe"
W, H = 1920, 1080
FPS = 24

# Palette
C_FOREST = (20, 108, 67)      # #146C43
C_DEEP = (11, 63, 38)         # #0B3F26
C_MINT = (124, 240, 174)      # #7CF0AE
C_CREAM = (246, 248, 245)     # #F6F8F5
C_WHITE = (255, 255, 255)
C_INK = (16, 34, 24)          # #102218
C_MUTED = (68, 88, 77)        # #44584D
C_LINE = (214, 224, 218)      # #D6E0DA
C_YELLOW = (232, 163, 23)     # #E8A317
C_RED = (200, 30, 43)         # #C81E2B
C_SDG2 = (221, 166, 58)
C_SDG12 = (191, 139, 46)
C_SDG13 = (63, 126, 68)

# Fonts
def load_font(name, size):
    paths = [
        rf"C:\Windows\Fonts\{name}",
        r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\arial.ttf",
    ]
    for p in paths:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

F_HERO = load_font("segoeuib.ttf", 84)
F_H1 = load_font("segoeuib.ttf", 54)
F_H2 = load_font("segoeuib.ttf", 34)
F_H3 = load_font("segoeuib.ttf", 26)
F_BODY = load_font("segoeui.ttf", 24)
F_SMALL = load_font("segoeui.ttf", 20)
F_KICKER = load_font("segoeuib.ttf", 19)
F_SUB = load_font("segoeuib.ttf", 28)

def ease_out(x):
    x = max(0.0, min(1.0, x))
    return 1.0 - (1.0 - x) ** 3

def ease_io(x):
    x = max(0.0, min(1.0, x))
    return 3 * x * x - 2 * x * x * x

def lerp(a, b, t):
    return a + (b - a) * t

def blend_color(c1, c2, t):
    return tuple(int(lerp(c1[i], c2[i], t)) for i in range(3))

# Load & pre-scale assets
def load_img(rel_path):
    p = os.path.join(ROOT_DIR, rel_path)
    return Image.open(p).convert("RGB")

IMG_FIELD = load_img("assets/header-field.jpg")
IMG_FARM = load_img("assets/intro-farm.jpg")
IMG_SCAN = load_img("assets/intro-scan.jpg")
IMG_SOIL = load_img("assets/header-soil.jpg")

UI_SCREENS = {
    k: Image.open(os.path.join(OUT_DIR, "ui_screens", f"ui_{k}.png")).convert("RGB")
    for k in ["home", "scan", "crop", "weather", "officer"]
}

def draw_cover_crop(img, box_w, box_h, zoom=1.0, pan_x=0.5, pan_y=0.5):
    iw, ih = img.size
    scale = max(box_w / iw, box_h / ih) * zoom
    nw, nh = int(iw * scale), int(ih * scale)
    resized = img.resize((nw, nh), Image.Resampling.BILINEAR)
    max_x = max(0, nw - box_w)
    max_y = max(0, nh - box_h)
    ox = int(max_x * pan_x)
    oy = int(max_y * pan_y)
    return resized.crop((ox, oy, ox + box_w, oy + box_h))

def draw_logo(draw, cx, cy, size, dark_bg=False):
    r = size // 2
    # Rounded square badge
    pad = int(size * 0.14)
    draw.rounded_rectangle([cx - r, cy - r, cx + r, cy + r], radius=int(size * 0.26), fill=C_WHITE if dark_bg else C_FOREST)
    # Inner circle
    ir = int(r * 0.72)
    draw.ellipse([cx - ir, cy - ir, cx + ir, cy + ir], fill=C_FOREST if dark_bg else C_WHITE)
    # Leaf polygon
    leaf_pts = [
        (cx, cy + int(ir * 0.62)),
        (cx - int(ir * 0.48), cy + int(ir * 0.15)),
        (cx - int(ir * 0.35), cy - int(ir * 0.32)),
        (cx, cy - int(ir * 0.65)),
        (cx + int(ir * 0.35), cy - int(ir * 0.32)),
        (cx + int(ir * 0.48), cy + int(ir * 0.15)),
    ]
    draw.polygon(leaf_pts, fill=C_MINT if dark_bg else C_FOREST)
    # Vein
    vw = max(2, int(size * 0.04))
    vc = C_DEEP if dark_bg else C_WHITE
    draw.line([(cx, cy + int(ir * 0.5)), (cx, cy - int(ir * 0.32))], fill=vc, width=vw)
    draw.line([(cx, cy + int(ir * 0.1)), (cx - int(ir * 0.24), cy - int(ir * 0.12))], fill=vc, width=vw)
    draw.line([(cx, cy - int(ir * 0.05)), (cx + int(ir * 0.24), cy - int(ir * 0.27))], fill=vc, width=vw)

def draw_wrapped(draw, text, x, y, font, fill, max_w, line_h=None):
    avg_cw = max(10, font.size * 0.52)
    cols = max(15, int(max_w / avg_cw))
    lines = textwrap.wrap(text, width=cols)
    lh = line_h or int(font.size * 1.38)
    for i, ln in enumerate(lines):
        draw.text((x, y + i * lh), ln, font=font, fill=fill)
    return len(lines) * lh

def draw_kicker(draw, text, x, y, bg=(232, 243, 237), fg=C_FOREST):
    bbox = draw.textbbox((0, 0), text, font=F_KICKER)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.rounded_rectangle([x, y, x + tw + 28, y + th + 16], radius=8, fill=bg)
    draw.text((x + 14, y + 6), text, font=F_KICKER, fill=fg)

def draw_header_bar(draw, scene_label):
    draw_logo(draw, 86, 56, 44, dark_bg=False)
    draw.text((120, 40), "CHOPS", font=F_H3, fill=C_DEEP)
    bbox = draw.textbbox((0, 0), scene_label, font=F_SMALL)
    tw = bbox[2] - bbox[0]
    draw.text((W - 72 - tw, 44), scene_label, font=F_SMALL, fill=C_MUTED)
    draw.line([(64, 92), (W - 64, 92)], fill=C_LINE, width=2)

# Pre-build static gradient / photo helpers where needed
def make_scene1(t, dur):
    # Deep forest green + field background with subtle motion
    p = t / dur
    bg = draw_cover_crop(IMG_FIELD, W, H, zoom=1.05 + 0.08 * ease_io(p), pan_x=0.3 + 0.4 * p, pan_y=0.65)
    # Blend with deep green
    arr = np.asarray(bg, dtype=np.float32)
    tint = np.array([11, 63, 38], dtype=np.float32)
    mixed = arr * 0.28 + tint * 0.72
    im = Image.fromarray(mixed.astype(np.uint8))
    draw = ImageDraw.Draw(im)

    # Expanding subtle mint rings behind logo
    cx, cy = W // 2, 340
    for ri in range(2):
        rp = ((p * 2.2 + ri * 0.45) % 1.0)
        rr = int(85 + rp * 110)
        col = blend_color(C_MINT, C_DEEP, rp)
        draw.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=col, width=3)

    s_pop = ease_out(min(1.0, t / 1.1))
    lsize = max(40, int(156 * (0.6 + 0.4 * s_pop)))
    draw_logo(draw, cx, cy, lsize, dark_bg=True)

    if t > 0.6:
        a = ease_out((t - 0.6) / 0.8)
        y_off = int((1 - a) * 24)
        title = "CHOPS"
        tb = draw.textbbox((0, 0), title, font=F_HERO)
        draw.text((cx - (tb[2] - tb[0]) // 2, 445 + y_off), title, font=F_HERO, fill=C_WHITE)

    if t > 1.2:
        a = ease_out((t - 1.2) / 0.8)
        y_off = int((1 - a) * 20)
        sub = "Bangla AI-Powered Smart Agriculture Assistant"
        sb = draw.textbbox((0, 0), sub, font=F_H2)
        draw.text((cx - (sb[2] - sb[0]) // 2, 550 + y_off), sub, font=F_H2, fill=C_MINT)

    if t > 2.2:
        a = ease_out((t - 2.2) / 0.8)
        y_off = int((1 - a) * 16)
        tag = "Smarter Farming Decisions in Every Farmer's Pocket"
        tb2 = draw.textbbox((0, 0), tag, font=F_BODY)
        draw.text((cx - (tb2[2] - tb2[0]) // 2, 610 + y_off), tag, font=F_BODY, fill=(220, 242, 229))

    return im

def make_scene2(t, dur):
    im = Image.new("RGB", (W, H), C_CREAM)
    draw = ImageDraw.Draw(im)
    draw_header_bar(draw, "01 · THE PROBLEM")

    draw_kicker(draw, "CHALLENGES IN THE FIELD", 72, 122, bg=(251, 232, 234), fg=C_RED)
    draw.text((72, 174), "Why Smallholder Farmers Lose Harvests", font=F_H1, fill=C_INK)

    # Left: framed Bangladeshi farm illustration with gentle pan
    p = t / dur
    farm_crop = draw_cover_crop(IMG_FARM, 760, 620, zoom=1.06 + 0.06 * p, pan_x=0.15 + 0.7 * ease_io(p), pan_y=0.5)
    im.paste(farm_crop, (72, 270))
    draw.rounded_rectangle([72, 270, 832, 890], radius=18, outline=C_LINE, width=3)
    # Caption bar over image bottom
    draw.rounded_rectangle([96, 806, 808, 868], radius=12, fill=C_DEEP)
    draw.text((120, 822), "Delayed expert access & weather shocks put yields at risk", font=F_SMALL, fill=C_WHITE)

    # Right: 4 problem cards sliding in staggered
    probs = [
        ("1. Limited Expert Access", "Reaching an agriculture officer takes days when crops fall sick.", C_RED, 0.4),
        ("2. Delayed Disease Detection", "Without guidance, identifying symptoms early is difficult and costly.", C_YELLOW, 2.5),
        ("3. Unnecessary Chemical Use", "Guesswork leads to wrong or excessive pesticides, harming soil and health.", C_RED, 6.0),
        ("4. Unpredictable Weather", "Sudden rain, storms, and humidity spikes ruin sprays and harvests.", (30, 90, 168), 11.0),
    ]
    for i, (ttl, desc, col, delay) in enumerate(probs):
        prog = ease_out((t - delay) / 0.7) if t > delay else 0.0
        if prog <= 0:
            continue
        x = int(880 + (1 - prog) * 60)
        y = 270 + i * 158
        draw.rounded_rectangle([x, y, x + 968, y + 136], radius=14, fill=C_WHITE, outline=C_LINE, width=2)
        draw.rounded_rectangle([x, y, x + 8, y + 136], radius=4, fill=col)
        draw.text((x + 30, y + 20), ttl, font=F_H3, fill=C_INK)
        draw_wrapped(draw, desc, x + 30, y + 60, F_BODY, C_MUTED, 900)

    return im

def make_scene3(t, dur):
    im = Image.new("RGB", (W, H), C_CREAM)
    draw = ImageDraw.Draw(im)
    draw_header_bar(draw, "02 · UN SUSTAINABLE DEVELOPMENT GOALS")

    draw_kicker(draw, "ALIGNED GLOBAL IMPACT", 72, 122)
    draw.text((72, 174), "Exact UN SDG Targets Aligned with CHOPS", font=F_H1, fill=C_INK)

    sdgs = [
        ("SDG 2", "Zero Hunger", "Target 2.4 · Direct Alignment", C_SDG2,
         ["Sustainable food production systems", "Resilient agricultural practices", "Climate adaptation & productivity"],
         "CHOPS Feature: AI crop disease detection & weather advisory.", 0.5, True),
        ("SDG 12", "Responsible Consumption", "Target 12.4 · Supporting", C_SDG12,
         ["Sound management of chemicals", "Reduce harmful chemical releases", "Minimize health & soil impacts"],
         "CHOPS Feature: Localized treatment advice to avoid unnecessary sprays.", 6.5, False),
        ("SDG 13", "Climate Action", "Target 13.1 · Supporting", C_SDG13,
         ["Resilience to climate hazards", "Improve adaptive capacity", "Prepare for extreme weather"],
         "CHOPS Feature: Actionable weather advisory for farmers.", 12.5, False),
    ]

    cw = 568
    for i, (code, name, tgt, col, bullets, feat, delay, primary) in enumerate(sdgs):
        prog = ease_out((t - delay) / 0.75) if t > delay else 0.0
        if prog <= 0:
            continue
        x = 72 + i * (cw + 36)
        y = int(268 + (1 - prog) * 35)
        border_col = C_FOREST if primary else C_LINE
        bw = 4 if primary else 2
        draw.rounded_rectangle([x, y, x + cw, y + 510], radius=16, fill=C_WHITE, outline=border_col, width=bw)

        # Official SDG-style color block header
        draw.rounded_rectangle([x + 20, y + 20, x + 132, y + 112], radius=12, fill=col)
        draw.text((x + 32, y + 48), code, font=F_H2, fill=C_WHITE)

        draw.text((x + 150, y + 26), name, font=F_H2, fill=C_INK)
        draw_kicker(draw, tgt, x + 150, y + 72, bg=C_CREAM, fg=C_DEEP)

        by = y + 148
        for b in bullets:
            draw.ellipse([x + 26, by + 10, x + 36, by + 20], fill=col)
            h_used = draw_wrapped(draw, b, x + 48, by, F_BODY, C_INK, cw - 76)
            by += h_used + 16

        draw.line([(x + 24, y + 382), (x + cw - 24, y + 382)], fill=C_LINE, width=2)
        draw_wrapped(draw, feat, x + 24, y + 400, F_SMALL, C_FOREST, cw - 48)

    # Disclaimer banner
    if t > 2.0:
        draw.rounded_rectangle([72, 814, W - 72, 888], radius=12, fill=(254, 249, 236), outline=(231, 199, 122), width=2)
        draw.text((98, 836), "Note: These are aligned targets—CHOPS does not claim to have achieved full UN targets. Strongest alignment: Target 2.4.", font=F_BODY, fill=(110, 73, 0))

    return im

def make_scene4(t, dur):
    im = Image.new("RGB", (W, H), C_CREAM)
    draw = ImageDraw.Draw(im)
    draw_header_bar(draw, "03 · OUR SOLUTION")

    draw_kicker(draw, "HOW CHOPS WORKS", 72, 122)
    draw.text((72, 172), "Complete Bangla AI Farming Workflow", font=F_H1, fill=C_INK)

    # Smartphone mockup on left
    px, py, pw, ph = 120, 260, 340, 670
    draw.rounded_rectangle([px - 12, py - 12, px + pw + 12, py + ph + 12], radius=44, fill=C_INK)
    # Pick screen based on t
    if t < 6.0:
        sk = "home"
    elif t < 16.0:
        sk = "scan"
    elif t < 29.0:
        sk = "crop"
    elif t < 36.0:
        sk = "officer"
    else:
        sk = "weather"
    scr = UI_SCREENS[sk].resize((pw, ph), Image.Resampling.BILINEAR)
    im.paste(scr, (px, py))

    # Animated scan line when on scan screen
    if sk == "scan":
        scan_p = ((t - 6.0) * 0.65) % 1.0
        sy = int(py + 140 + scan_p * 310)
        draw.line([(px + 40, sy), (px + pw - 40, sy)], fill=C_MINT, width=5)

    # Right: 8-step workflow grid (2 columns x 4 rows)
    steps = [
        ("1. Open CHOPS", "Simple Bangla UI built for low-literacy farmers.", 0.5),
        ("2. Capture Crop or Leaf", "Supports both single-leaf and whole-plant photos.", 4.5),
        ("3. Upload Image", "Camera capture or gallery upload in one tap.", 8.5),
        ("4. AI Image Analysis", "Checks clarity and routes to crop or soil flow.", 13.0),
        ("5. Disease Identification", "Detects likely disease with confidence score.", 17.5),
        ("6. Disease Information", "Clear Bangla explanation and Bangla voice audio.", 22.0),
        ("7. Localized Treatment", "Safe steps + 70% gate for officer escalation.", 27.5),
        ("8. Weather Advisory", "7-day & mood-based warnings protect every spray.", 36.0),
    ]
    col_w = 620
    for idx, (st_title, st_desc, delay) in enumerate(steps):
        col = idx // 4
        row = idx % 4
        x = 540 + col * (col_w + 30)
        y = 268 + row * 164
        active = t >= delay
        is_current = active and (idx == len(steps) - 1 or t < steps[idx + 1][2])
        bg = C_WHITE if active else (238, 243, 240)
        ol = C_FOREST if is_current else C_LINE
        bw = 3 if is_current else 2
        draw.rounded_rectangle([x, y, x + col_w, y + 142], radius=14, fill=bg, outline=ol, width=bw)
        badge_col = C_FOREST if active else C_MUTED
        draw.rounded_rectangle([x + 20, y + 22, x + 64, y + 66], radius=10, fill=badge_col)
        draw.text((x + 34, y + 28), str(idx + 1), font=F_H3, fill=C_WHITE)
        draw.text((x + 84, y + 24), st_title[3:], font=F_H3, fill=C_INK if active else C_MUTED)
        draw_wrapped(draw, st_desc, x + 84, y + 64, F_SMALL, C_MUTED, col_w - 106)

    return im

def make_scene5(t, dur):
    im = Image.new("RGB", (W, H), C_CREAM)
    draw = ImageDraw.Draw(im)
    draw_header_bar(draw, "04 · BUSINESS MODEL")

    draw_kicker(draw, "PROPOSED REVENUE MODEL", 72, 122)
    draw.text((72, 174), "Sustainable Growth Without Pricing Out Farmers", font=F_H1, fill=C_INK)

    pillars = [
        ("1. Freemium Model (Proposed)",
         "Basic crop disease detection & weather alerts stay free for farmers. Advanced features are offered via an optional premium tier.",
         C_FOREST, 0.6),
        ("2. B2B Partnerships (Proposed)",
         "Collaborations with agricultural organizations, NGOs, farmer cooperatives, and local agricultural service providers.",
         (30, 90, 168), 8.0),
        ("3. Institutional Services (Proposed)",
         "Potential paid analytics and advisory tooling for agricultural institutions, research groups, and development programs.",
         C_SDG12, 14.5),
        ("4. Premium Agricultural Insights (Proposed)",
         "Deeper crop health reports, regional trend summaries, and enhanced advisory services for institutional subscribers.",
         C_DEEP, 21.0),
    ]
    cw, ch = 868, 232
    for i, (ttl, desc, col, delay) in enumerate(pillars):
        prog = ease_out((t - delay) / 0.7) if t > delay else 0.0
        if prog <= 0:
            continue
        r_idx = i // 2
        c_idx = i % 2
        x = 72 + c_idx * (cw + 40)
        y = int(268 + r_idx * (ch + 28) + (1 - prog) * 28)
        draw.rounded_rectangle([x, y, x + cw, y + ch], radius=16, fill=C_WHITE, outline=C_LINE, width=2)
        draw.rounded_rectangle([x, y, x + cw, y + 10], radius=5, fill=col)
        draw.text((x + 28, y + 30), ttl, font=F_H2, fill=C_INK)
        draw_wrapped(draw, desc, x + 28, y + 86, F_BODY, C_MUTED, cw - 56)

    if t > 3.0:
        draw.rounded_rectangle([72, 804, W - 72, 888], radius=14, fill=C_DEEP)
        draw.text((104, 830), "Affordability Commitment: Essential disease scanning & weather warnings remain free for smallholder farmers.", font=F_H3, fill=C_WHITE)

    return im

def make_scene6(t, dur):
    # Closing: blend field + farmer scan photo -> final CHOPS lockup
    p = t / dur
    if t < 9.0:
        sub_p = t / 9.0
        bg = draw_cover_crop(IMG_SCAN, W, H, zoom=1.04 + 0.08 * sub_p, pan_x=0.5, pan_y=0.45)
        arr = np.asarray(bg, dtype=np.float32)
        tint = np.array([11, 63, 38], dtype=np.float32)
        mixed = arr * 0.38 + tint * 0.62
        im = Image.fromarray(mixed.astype(np.uint8))
        draw = ImageDraw.Draw(im)
        draw_kicker(draw, "THE FUTURE OF AGRICULTURE", 72, 100, bg=(255, 255, 255), fg=C_DEEP)
        draw.text((72, 165), "Bringing Smarter Agriculture", font=F_HERO, fill=C_WHITE)
        draw.text((72, 265), "Closer to Every Farmer", font=F_HERO, fill=C_MINT)
        draw_wrapped(draw, "Accessible Bangla design, voice guidance, and responsible AI guardrails—turning every smartphone into a trusted farming companion.", 72, 395, F_H2, (230, 248, 236), 1100)
        return im
    else:
        lt = t - 9.0
        bg = draw_cover_crop(IMG_FIELD, W, H, zoom=1.06 + 0.06 * ((lt) / max(1.0, dur - 9.0)), pan_x=0.5, pan_y=0.7)
        arr = np.asarray(bg, dtype=np.float32)
        tint = np.array([11, 63, 38], dtype=np.float32)
        mixed = arr * 0.24 + tint * 0.76
        im = Image.fromarray(mixed.astype(np.uint8))
        draw = ImageDraw.Draw(im)

        cx, cy = W // 2, 310
        a = ease_out(lt / 0.9)
        draw_logo(draw, cx, cy, int(148 * (0.7 + 0.3 * a)), dark_bg=True)
        tb = draw.textbbox((0, 0), "CHOPS", font=F_HERO)
        draw.text((cx - (tb[2] - tb[0]) // 2, 415), "CHOPS", font=F_HERO, fill=C_WHITE)

        tag = "Smarter Farming, Healthier Future."
        tgb = draw.textbbox((0, 0), tag, font=F_H2)
        draw.text((cx - (tgb[2] - tgb[0]) // 2, 525), tag, font=F_H2, fill=C_MINT)

        quote = "\"Because healthier crops today mean a more sustainable tomorrow.\""
        qb = draw.textbbox((0, 0), quote, font=F_BODY)
        draw.text((cx - (qb[2] - qb[0]) // 2, 595), quote, font=F_BODY, fill=(225, 245, 232))
        return im

SCENE_FNS = {
    "scene1": make_scene1,
    "scene2": make_scene2,
    "scene3": make_scene3,
    "scene4": make_scene4,
    "scene5": make_scene5,
    "scene6": make_scene6,
}

def draw_subtitle(im, text):
    if not text:
        return im
    lines = textwrap.wrap(text, width=68)[:2]
    draw = ImageDraw.Draw(im)
    lh = 36
    max_w = max(draw.textbbox((0, 0), ln, font=F_SUB)[2] for ln in lines)
    box_w = max_w + 56
    box_h = len(lines) * lh + 26
    x0 = (W - box_w) // 2
    y0 = H - box_h - 40
    # Dark translucent pill via numpy blend
    arr = np.asarray(im, dtype=np.uint8).copy()
    sub_region = arr[y0:y0 + box_h, x0:x0 + box_w].astype(np.float32)
    arr[y0:y0 + box_h, x0:x0 + box_w] = (sub_region * 0.22 + np.array([10, 24, 16], dtype=np.float32) * 0.78).astype(np.uint8)
    im2 = Image.fromarray(arr)
    d2 = ImageDraw.Draw(im2)
    d2.rounded_rectangle([x0, y0, x0 + box_w, y0 + box_h], radius=14, outline=(124, 240, 174), width=2)
    for i, ln in enumerate(lines):
        lw = d2.textbbox((0, 0), ln, font=F_SUB)[2]
        d2.text(((W - lw) // 2, y0 + 12 + i * lh), ln, font=F_SUB, fill=C_WHITE)
    return im2

def main():
    with open(os.path.join(OUT_DIR, "timings.json"), "r", encoding="utf-8") as f:
        meta = json.load(f)

    total_dur = meta["total_duration"]
    scenes = meta["scenes"]
    subs = meta["subtitles"]
    total_frames = int(math.ceil(total_dur * FPS))
    wav_path = os.path.join(OUT_DIR, "audio_master.wav")
    mp4_path = os.path.join(ROOT_DIR, "CHOPS-Pitch-Video.mp4")

    cmd = [
        FFMPEG, "-y",
        "-f", "rawvideo", "-vcodec", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-i", wav_path,
        "-c:v", "libopenh264", "-b:v", "4500k", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k",
        "-shortest", "-movflags", "+faststart",
        mp4_path
    ]
    print(f"Rendering {total_frames} frames ({total_dur:.2f}s) -> {mp4_path}", flush=True)
    log_f = open(os.path.join(OUT_DIR, "ffmpeg.log"), "w", encoding="utf-8")
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=log_f)

    sub_idx = 0
    for fi in range(total_frames):
        t = fi / FPS
        # Find active scene
        cur_sc = scenes[-1]
        sc_idx = len(scenes) - 1
        for i, sc in enumerate(scenes):
            if sc["start"] <= t < sc["end"]:
                cur_sc = sc
                sc_idx = i
                break

        local_t = t - cur_sc["start"]
        frame = SCENE_FNS[cur_sc["id"]](local_t, cur_sc["duration"])

        # Smooth 0.45s cross-dissolve at scene start (except scene 1)
        if sc_idx > 0 and local_t < 0.45:
            prev_sc = scenes[sc_idx - 1]
            prev_frame = SCENE_FNS[prev_sc["id"]](prev_sc["duration"], prev_sc["duration"])
            alpha = local_t / 0.45
            frame = Image.blend(prev_frame, frame, alpha)

        # Find active subtitle
        while sub_idx < len(subs) and subs[sub_idx]["end"] < t:
            sub_idx += 1
        active_sub = ""
        if sub_idx < len(subs) and subs[sub_idx]["start"] <= t <= subs[sub_idx]["end"]:
            active_sub = subs[sub_idx]["text"]

        if active_sub:
            frame = draw_subtitle(frame, active_sub)

        proc.stdin.write(frame.tobytes())
        if fi % (FPS * 20) == 0:
            print(f"Rendered {fi}/{total_frames} frames ({t:.1f}s)", flush=True)

    proc.stdin.close()
    ret = proc.wait()
    log_f.close()
    if ret != 0:
        err = open(os.path.join(OUT_DIR, "ffmpeg.log"), encoding="utf-8", errors="ignore").read()
        raise RuntimeError(f"ffmpeg failed ({ret}): {err[-500:]}")
    print("MP4 render complete:", mp4_path, "size:", os.path.getsize(mp4_path), flush=True)

if __name__ == "__main__":
    main()
