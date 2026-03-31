#!/usr/bin/env python3
"""
Generate iPhone device frame template PNG.
Output: assets/device_frame.png — standalone device image (not positioned on canvas).
compose.py positions this dynamically based on text height.
"""

from PIL import Image, ImageDraw, ImageChops

import os

# ── Device dimensions configurations ───────────────────────────────────────────────

DEVICES = {
    "iphone": {
        "DEVICE_W": 1030,
        "DEVICE_H": 2800,
        "DEVICE_CORNER_R": 77,
        "BEZEL": 15,
        "SCREEN_CORNER_R": 62,
        "DI_W": 130,               # Dynamic Island width
        "DI_H": 38,                # Dynamic Island height
        "DI_TOP": 14,              # offset from top of screen
        "HAS_ISLAND": True,
        "OUTPUT": "assets/device_frame.png",
        "CANVAS_W": 1290,
    },
    "android": {
        "DEVICE_W": 1030,
        "DEVICE_H": 2800,
        "DEVICE_CORNER_R": 50,
        "BEZEL": 15,
        "SCREEN_CORNER_R": 40,
        "CAM_R": 15,               # Front camera hole radius
        "CAM_TOP": 30,             # offset from top of screen
        "HAS_ISLAND": False,
        "HAS_HOLE_PUNCH": True,
        "OUTPUT": "assets/device_frame_android.png",
        "CANVAS_W": 1290,
    },
    "android-tablet": {
        "DEVICE_W": 2048,
        "DEVICE_H": 2732, # Tablet is typically wider or different ratio, but let's use a standard portrait tablet ratio for scaffolding
        "DEVICE_CORNER_R": 40,
        "BEZEL": 30,
        "SCREEN_CORNER_R": 20,
        "HAS_ISLAND": False,
        "HAS_HOLE_PUNCH": False,
        "OUTPUT": "assets/device_frame_android_tablet.png",
        "CANVAS_W": 2500, # A wider canvas for tablet
    }
}


def generate(device_type):
    config = DEVICES[device_type]
    DEVICE_W = config["DEVICE_W"]
    DEVICE_H = config["DEVICE_H"]
    DEVICE_CORNER_R = config["DEVICE_CORNER_R"]
    BEZEL = config["BEZEL"]
    SCREEN_CORNER_R = config["SCREEN_CORNER_R"]

    SCREEN_W = DEVICE_W - 2 * BEZEL
    SCREEN_H = DEVICE_H - 2 * BEZEL

    frame = Image.new("RGBA", (DEVICE_W, DEVICE_H), (0, 0, 0, 0))
    fd = ImageDraw.Draw(frame)

    # ── Device body (dark grey outer, darker inner) ─────────────────
    fd.rounded_rectangle(
        [0, 0, DEVICE_W - 1, DEVICE_H - 1],
        radius=DEVICE_CORNER_R,
        fill=(30, 30, 30, 255),
    )
    fd.rounded_rectangle(
        [1, 1, DEVICE_W - 2, DEVICE_H - 2],
        radius=DEVICE_CORNER_R - 1,
        fill=(20, 20, 20, 255),
    )

    # ── Screen cutout (transparent) ─────────────────────────────────
    screen_x = BEZEL
    screen_y = BEZEL

    cutout = Image.new("L", (DEVICE_W, DEVICE_H), 255)
    ImageDraw.Draw(cutout).rounded_rectangle(
        [screen_x, screen_y, screen_x + SCREEN_W, screen_y + SCREEN_H],
        radius=SCREEN_CORNER_R,
        fill=0,
    )
    frame.putalpha(ImageChops.multiply(frame.getchannel("A"), cutout))

    # ── Camera / Dynamic Island ──────────────────────────────────────────────
    if config.get("HAS_ISLAND"):
        DI_W = config["DI_W"]
        DI_H = config["DI_H"]
        DI_TOP = config["DI_TOP"]
        di_x = (DEVICE_W - DI_W) // 2
        di_y = screen_y + DI_TOP
        ImageDraw.Draw(frame).rounded_rectangle(
            [di_x, di_y, di_x + DI_W, di_y + DI_H],
            radius=DI_H // 2,
            fill=(0, 0, 0, 255),
        )
    elif config.get("HAS_HOLE_PUNCH"):
        CAM_R = config["CAM_R"]
        CAM_TOP = config["CAM_TOP"]
        cam_x = (DEVICE_W) // 2
        cam_y = screen_y + CAM_TOP
        ImageDraw.Draw(frame).ellipse(
            [cam_x - CAM_R, cam_y - CAM_R, cam_x + CAM_R, cam_y + CAM_R],
            fill=(0, 0, 0, 255),
        )

    # ── Side buttons ────────────────────────────────────────────────
    btn_color = (25, 25, 25, 255)
    fd2 = ImageDraw.Draw(frame)

    if device_type == "iphone":
        # Power button (right side)
        fd2.rounded_rectangle(
            [DEVICE_W, 340, DEVICE_W + 4, 460],
            radius=2, fill=btn_color,
        )
        # Volume up (left side)
        fd2.rounded_rectangle(
            [-4, 280, 0, 360],
            radius=2, fill=btn_color,
        )
        # Volume down (left side)
        fd2.rounded_rectangle(
            [-4, 380, 0, 460],
            radius=2, fill=btn_color,
        )
        # Silent switch (left side)
        fd2.rounded_rectangle(
            [-4, 180, 0, 220],
            radius=2, fill=btn_color,
        )
    else:
        # Generic android buttons on right
        # Power button
        fd2.rounded_rectangle(
            [DEVICE_W, 400, DEVICE_W + 4, 500],
            radius=2, fill=btn_color,
        )
        # Volume rocker
        fd2.rounded_rectangle(
            [DEVICE_W, 200, DEVICE_W + 4, 350],
            radius=2, fill=btn_color,
        )

    out = config["OUTPUT"]
    os.makedirs(os.path.dirname(out), exist_ok=True)
    frame.save(out, "PNG")
    print(f"✓ {out} ({DEVICE_W}×{DEVICE_H})")
    print(f"  BEZEL={BEZEL}, SCREEN_W={SCREEN_W}, SCREEN_H={SCREEN_H}")
    print(f"  SCREEN_CORNER_R={SCREEN_CORNER_R}")


if __name__ == "__main__":
    for device in DEVICES:
        generate(device)
