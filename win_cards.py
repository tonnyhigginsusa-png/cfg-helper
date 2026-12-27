"""Dynamic PNG receipt card generator for real verified daily winners."""
from __future__ import annotations

import time
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

PROOFS_DIR = Path(__file__).resolve().parent / "assets" / "proofs"

_FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
_FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
_FONT_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"


def _font(path: str, size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default()


def generate_winner_card(
    target_id: int,
    handle: str,
    code: str,
    slots_filled: int,
    slots_needed: int,
    value: str = "",
    created_at: int | None = None,
) -> Path:
    """Render a factual Verified Draw Receipt image for a confirmed winner."""
    PROOFS_DIR.mkdir(parents=True, exist_ok=True)
    out = PROOFS_DIR / f"win_{target_id}.png"

    w, h = 960, 540
    img = Image.new("RGB", (w, h), "#0d111a")
    draw = ImageDraw.Draw(img)

    # Top TikTok-style cyan/pink dual bar
    draw.rectangle([0, 0, w // 2, 10], fill="#25f4ee")
    draw.rectangle([w // 2, 0, w, 10], fill="#fe2c55")

    # Outer sleek card panel
    draw.rounded_rectangle([36, 36, w - 36, h - 36], radius=24, fill="#151b28", outline="#263147", width=2)

    # Top gold verified badge pill
    draw.rounded_rectangle([72, 68, 430, 114], radius=22, fill="#1d2c26", outline="#22c55e", width=2)
    draw.text((92, 79), "VERIFIED DAILY DRAW WINNER", fill="#4ade80", font=_font(_FONT_BOLD, 20))

    # Right timestamp pill
    ts = int(created_at or time.time())
    ts_str = time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime(ts))
    draw.text((w - 315, 81), ts_str, fill="#94a3b8", font=_font(_FONT_REG, 19))

    # Main Title
    draw.text((72, 140), "TikTok Slash & Free • Slash 4 Slash", fill="#f8fafc", font=_font(_FONT_BOLD, 34))
    draw.text((72, 188), f"Member: {handle or 'Verified Member'}", fill="#cbd5e1", font=_font(_FONT_REG, 24))

    # 3 metric tiles
    tiles = [
        ("VERIFIED SLOTS", f"{slots_filled} / {slots_needed} Taps", "#25f4ee"),
        ("CARD VALUE", f"${value}" if value else "Verified Round", "#fbbf24"),
        ("LINK CODE", (code or "")[:14], "#f472b6"),
    ]
    tile_w = 252
    start_x = 72
    for idx, (label, val_txt, accent) in enumerate(tiles):
        x0 = start_x + idx * (tile_w + 30)
        y0, x1, y1 = 248, x0 + tile_w, 378
        draw.rounded_rectangle([x0, y0, x1, y1], radius=16, fill="#0f1522", outline=accent, width=2)
        draw.text((x0 + 20, y0 + 22), label, fill="#94a3b8", font=_font(_FONT_BOLD, 16))
        draw.text((x0 + 20, y0 + 62), val_txt, fill=accent, font=_font(_FONT_BOLD, 28 if idx < 2 else 22))

    # Footer proof audit stamp
    draw.rounded_rectangle([72, 410, w - 72, 474], radius=14, fill="#0f1522", outline="#1e293b", width=1)
    draw.text(
        (94, 431),
        f"Record #{target_id}  |  Live Link Verified  |  Anti-Cheat & Click-Gate Passed",
        fill="#cbd5e1",
        font=_font(_FONT_MONO, 17),
    )

    img.save(out, format="PNG")
    return out
