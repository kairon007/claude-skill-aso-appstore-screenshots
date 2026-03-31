#!/usr/bin/env python3
"""
App Store Screenshot Composer
Composites headline text, device frame template, and app screenshot
into a pixel-perfect 1290×2796 App Store Connect image.

The device frame is positioned dynamically based on text height,
matching the proportions seen in professional App Store screenshots.
"""

import argparse
import os
from PIL import Image, ImageDraw, ImageFont, ImageChops

# ── Typography ──────────────────────────────────────────────────────
FONT_PATH = "/Library/Fonts/SF-Pro-Display-Black.otf"


def get_device_config(device_type):
    if device_type == "iphone":
        return {
            "CANVAS_W": 1290,
            "CANVAS_H": 2796,
            "DEVICE_W": 1030,
            "BEZEL": 15,
            "SCREEN_CORNER_R": 62,
            "DEVICE_Y": 720,
            "MIN_TEXT_DEVICE_GAP": 40,
            "VERB_SIZE_MAX": 256,
            "VERB_SIZE_MIN": 150,
            "DESC_SIZE": 124,
            "VERB_DESC_GAP": 20,
            "DESC_LINE_GAP": 24,
            "FRAME_PATH": os.path.join(os.path.dirname(__file__), "assets", "device_frame.png")
        }
    elif device_type == "android":
        return {
            "CANVAS_W": 1290,
            "CANVAS_H": 2796,
            "DEVICE_W": 1030,
            "BEZEL": 15,
            "SCREEN_CORNER_R": 40,
            "DEVICE_Y": 720,
            "MIN_TEXT_DEVICE_GAP": 40,
            "VERB_SIZE_MAX": 256,
            "VERB_SIZE_MIN": 150,
            "DESC_SIZE": 124,
            "VERB_DESC_GAP": 20,
            "DESC_LINE_GAP": 24,
            "FRAME_PATH": os.path.join(os.path.dirname(__file__), "assets", "device_frame_android.png")
        }
    elif device_type == "android-tablet":
        return {
            "CANVAS_W": 2500,
            "CANVAS_H": 2732,
            "DEVICE_W": 2048,
            "BEZEL": 30,
            "SCREEN_CORNER_R": 20,
            "DEVICE_Y": 850,
            "MIN_TEXT_DEVICE_GAP": 60,
            "VERB_SIZE_MAX": 350,
            "VERB_SIZE_MIN": 200,
            "DESC_SIZE": 180,
            "VERB_DESC_GAP": 40,
            "DESC_LINE_GAP": 40,
            "FRAME_PATH": os.path.join(os.path.dirname(__file__), "assets", "device_frame_android_tablet.png")
        }
    else:
        raise ValueError(f"Unknown device type: {device_type}")


def hex_to_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4))


def word_wrap(draw, text, font, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        test = f"{cur} {w}".strip()
        if draw.textlength(test, font=font) <= max_w:
            cur = test
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit_font(text, max_w, size_max, size_min, font_path=FONT_PATH):
    """Return the largest font size where text fits within max_w."""
    dummy = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    for size in range(size_max, size_min - 1, -4):
        try:
            font = ImageFont.truetype(font_path, size)
        except OSError:
            font = ImageFont.load_default()
            return font
        bbox = dummy.textbbox((0, 0), text, font=font)
        if (bbox[2] - bbox[0]) <= max_w:
            return font
    try:
        return ImageFont.truetype(font_path, size_min)
    except OSError:
        return ImageFont.load_default()


def draw_centered(draw, y, text, font, canvas_w, desc_line_gap, max_w=None):
    lines = word_wrap(draw, text, font, max_w) if max_w else [text]
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        h = bbox[3] - bbox[1]
        # Use anchor="mt" (middle-top) for pixel-perfect horizontal centering
        # Adjust y by bbox[1] offset so text top aligns with intended position
        draw.text((canvas_w // 2, y - bbox[1]), line, fill="white", font=font, anchor="mt")
        y += h + desc_line_gap
    return y


def compose(bg_hex, verb, desc, screenshot_path, output_path, device_type="iphone"):
    bg = hex_to_rgb(bg_hex)

    cfg = get_device_config(device_type)
    CANVAS_W = cfg["CANVAS_W"]
    CANVAS_H = cfg["CANVAS_H"]
    DEVICE_W = cfg["DEVICE_W"]
    BEZEL = cfg["BEZEL"]
    SCREEN_CORNER_R = cfg["SCREEN_CORNER_R"]
    DEVICE_Y = cfg["DEVICE_Y"]
    MIN_TEXT_DEVICE_GAP = cfg["MIN_TEXT_DEVICE_GAP"]
    VERB_SIZE_MAX = cfg["VERB_SIZE_MAX"]
    VERB_SIZE_MIN = cfg["VERB_SIZE_MIN"]
    DESC_SIZE = cfg["DESC_SIZE"]
    VERB_DESC_GAP = cfg["VERB_DESC_GAP"]
    DESC_LINE_GAP = cfg["DESC_LINE_GAP"]
    FRAME_PATH = cfg["FRAME_PATH"]

    SCREEN_W = DEVICE_W - 2 * BEZEL
    MAX_TEXT_W = int(CANVAS_W * 0.92)
    MAX_VERB_W = int(CANVAS_W * 0.92)

    # ── 1. Canvas ───────────────────────────────────────────────────
    canvas = Image.new("RGBA", (CANVAS_W, CANVAS_H), (*bg, 255))
    draw = ImageDraw.Draw(canvas)

    # ── 2. Measure text, then center between top of canvas & device ─
    verb_font = fit_font(verb.upper(), MAX_VERB_W, VERB_SIZE_MAX, VERB_SIZE_MIN)
    try:
        desc_font = ImageFont.truetype(FONT_PATH, DESC_SIZE)
    except OSError:
        desc_font = ImageFont.load_default()

    # Measure total text block height (dry run at y=0)
    dummy = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    m_y = 0
    m_y = draw_centered(dummy, m_y, verb.upper(), verb_font, CANVAS_W, DESC_LINE_GAP)
    m_y += VERB_DESC_GAP
    text_height = draw_centered(dummy, m_y, desc.upper(), desc_font, CANVAS_W, DESC_LINE_GAP, max_w=MAX_TEXT_W)

    # Device at fixed Y; text starts at fixed position
    device_y = DEVICE_Y
    text_top = device_y - MIN_TEXT_DEVICE_GAP - text_height

    # Draw text at centered position
    y = text_top
    y = draw_centered(draw, y, verb.upper(), verb_font, CANVAS_W, DESC_LINE_GAP)
    y += VERB_DESC_GAP
    draw_centered(draw, y, desc.upper(), desc_font, CANVAS_W, DESC_LINE_GAP, max_w=MAX_TEXT_W)
    device_x = (CANVAS_W - DEVICE_W) // 2
    screen_x = device_x + BEZEL
    screen_y = device_y + BEZEL

    # ── 4. Screenshot into screen area ──────────────────────────────
    shot = Image.open(screenshot_path).convert("RGBA")

    # Scale to fill screen width
    scale = SCREEN_W / shot.width
    sc_w = SCREEN_W
    sc_h = int(shot.height * scale)
    shot = shot.resize((sc_w, sc_h), Image.LANCZOS)

    # Screen extends to bottom of canvas + overflow
    screen_h = CANVAS_H - screen_y + 500

    # Screen mask (rounded rect)
    scr_mask = Image.new("L", canvas.size, 0)
    ImageDraw.Draw(scr_mask).rounded_rectangle(
        [screen_x, screen_y, screen_x + SCREEN_W, screen_y + screen_h],
        radius=SCREEN_CORNER_R,
        fill=255,
    )

    # Black screen bg + screenshot on top
    scr_layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    ImageDraw.Draw(scr_layer).rounded_rectangle(
        [screen_x, screen_y, screen_x + SCREEN_W, screen_y + screen_h],
        radius=SCREEN_CORNER_R,
        fill=(0, 0, 0, 255),
    )
    scr_layer.paste(shot, (screen_x, screen_y))
    scr_layer.putalpha(scr_mask)

    canvas = Image.alpha_composite(canvas, scr_layer)

    # ── 6. Device frame template ───────────────────────────────────
    frame_template = Image.open(FRAME_PATH).convert("RGBA")

    # Place frame template onto canvas-sized layer at calculated position
    frame_layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    frame_layer.paste(frame_template, (device_x, device_y))
    canvas = Image.alpha_composite(canvas, frame_layer)

    # ── 7. Save ────────────────────────────────────────────────────
    canvas.convert("RGB").save(output_path, "PNG")
    print(f"✓ {output_path} ({CANVAS_W}×{CANVAS_H})")


def main():
    p = argparse.ArgumentParser(description="Compose App Store screenshot")
    p.add_argument("--bg", required=True, help="Background hex colour (#E31837)")
    p.add_argument("--verb", required=True, help="Action verb (TRACK)")
    p.add_argument("--desc", required=True, help="Benefit descriptor (TRADING CARD PRICES)")
    p.add_argument("--screenshot", required=True, help="Simulator screenshot path")
    p.add_argument("--output", required=True, help="Output file path")
    p.add_argument("--device", default="iphone", choices=["iphone", "android", "android-tablet"], help="Device type for frame and layout")
    args = p.parse_args()

    compose(args.bg, args.verb, args.desc, args.screenshot, args.output, args.device)


if __name__ == "__main__":
    main()
