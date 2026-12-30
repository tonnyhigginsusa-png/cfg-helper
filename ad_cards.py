"""Dynamic studio-styled PNG promotional ad cards for TikTok reward mini-games."""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ADS_DIR = Path(__file__).resolve().parent / "assets" / "ads"
GAME_KINDS = ("pro_gifts", "spinner", "tree", "ticket", "slash")

_FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
_FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
_FONT_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"

_CARD_SPECS = {
    "pro_gifts": {
        "badge": "TIKTOK PRO REWARDS  •  REAL GIFT CLAIMS",
        "title": "Claim Gift Cards, Echo Dot & Beauty",
        "sub": "AirPods, DotPods, Alexa & Medicube cosmetics via invite clicks",
        "accent": "#f472b6",
        "accent2": "#38bdf8",
        "pill_bg": "#291428",
        "tiles": [
            ("TECH & AUDIO", "AirPods • Echo Dot", "#38bdf8"),
            ("SKINCARE", "Medicube • Beauty", "#f472b6"),
            ("CARDS", "Gift Cards • $25+", "#4ade80"),
        ],
        "cta": "PASTE YOUR TIKTOK PRO LINK -> UNLOCK & CLAIM GIFTS FASTER",
    },
    "spinner": {
        "badge": "TIKTOK REWARDS  •  DAILY BONUS ALERT",
        "title": "Lucky Wheel & Free Spins",
        "sub": "Don't let today's bonus spins expire tonight",
        "accent": "#fbbf24",
        "accent2": "#f43f5e",
        "pill_bg": "#2b2112",
        "tiles": [
            ("GAME MODE", "Wheel & Spin", "#fbbf24"),
            ("BOOST", "Extra Spins", "#f43f5e"),
            ("RESET", "12:00 AM EST", "#25f4ee"),
        ],
        "cta": "PASTE YOUR SPIN LINK -> COMMUNITY CLICKS IT FOR YOU",
    },
    "tree": {
        "badge": "TIKTOK REWARDS  •  POINTS & WATER DROPS",
        "title": "Claim Tree Points & Rewards",
        "sub": "Grow your reward tree faster with 1-on-1 team clicks",
        "accent": "#4ade80",
        "accent2": "#facc15",
        "pill_bg": "#112b1c",
        "tiles": [
            ("GAME MODE", "Tree Points", "#4ade80"),
            ("DAILY DROP", "Claim Fast", "#facc15"),
            ("QUEUE", "Active 24/7", "#25f4ee"),
        ],
        "cta": "PASTE YOUR TREE LINK -> STACK DAILY POINTS TODAY",
    },
    "ticket": {
        "badge": "TIKTOK REWARDS  •  SHOP COUPONS & CREDITS",
        "title": "Purple Ticket & Shop Credits",
        "sub": "Combine Purple Ticket + Slash queue to cash out faster",
        "accent": "#c084fc",
        "accent2": "#ec4899",
        "pill_bg": "#261638",
        "tiles": [
            ("GAME MODE", "Purple Ticket", "#c084fc"),
            ("REWARD", "Shop Credits", "#ec4899"),
            ("VERIFIED", "Real Phones", "#4ade80"),
        ],
        "cta": "SHARE YOUR TICKET LINK -> CONVERT CLICKS INTO COUPONS",
    },
    "slash": {
        "badge": "TIKTOK SLASH & FREE  •  QUEUE PRIORITY",
        "title": "Finish Your $0 Slash Card",
        "sub": "24-hour timer is ticking — fill slots before midnight reset",
        "accent": "#25f4ee",
        "accent2": "#fe2c55",
        "pill_bg": "#102830",
        "tiles": [
            ("GAME MODE", "Slash & Free", "#25f4ee"),
            ("SPEED", "1-Tap Queue", "#fe2c55"),
            ("PRIVACY", "Protected", "#4ade80"),
        ],
        "cta": "DROP YOUR SLASH LINK -> HELP 1 USER, GET PUSHED NEXT",
    },
}


def _font(path: str, size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        try:
            return ImageFont.load_default(size=size)
        except TypeError:
            return ImageFont.load_default()


def _draw_game_emblem(draw: ImageDraw.ImageDraw, kind: str, cx: int, cy: int) -> None:
    """Draw a clean vector-like emblem on the right side of the header."""
    if kind == "spinner":
        r = 56
        colors = ("#f43f5e", "#fbbf24", "#25f4ee", "#a855f7", "#22c55e", "#fb923c")
        for i, col in enumerate(colors):
            draw.pieslice([cx - r, cy - r, cx + r, cy + r], start=i * 60, end=(i + 1) * 60, fill=col, outline="#0d111a", width=3)
        draw.ellipse([cx - 16, cy - 16, cx + 16, cy + 16], fill="#f8fafc", outline="#0d111a", width=3)
        draw.polygon([(cx, cy - r - 8), (cx - 10, cy - r + 10), (cx + 10, cy - r + 10)], fill="#fbbf24")
    elif kind == "tree":
        draw.rounded_rectangle([cx - 10, cy + 10, cx + 10, cy + 54], radius=4, fill="#a16207")
        for dx, dy, rad, col in ((0, -18, 36, "#16a34a"), (-24, 2, 26, "#22c55e"), (24, 2, 26, "#22c55e"), (0, -34, 24, "#4ade80")):
            draw.ellipse([cx + dx - rad, cy + dy - rad, cx + dx + rad, cy + dy + rad], fill=col)
        for dx, dy in ((-16, -8), (18, -12), (2, -32)):
            draw.ellipse([cx + dx - 8, cy + dy - 8, cx + dx + 8, cy + dy + 8], fill="#facc15", outline="#854d0e", width=2)
    elif kind == "ticket":
        draw.rounded_rectangle([cx - 60, cy - 34, cx + 60, cy + 34], radius=12, fill="#7e22ce", outline="#e9d5ff", width=3)
        draw.ellipse([cx - 68, cy - 12, cx - 52, cy + 12], fill="#151b28")
        draw.ellipse([cx + 52, cy - 12, cx + 68, cy + 12], fill="#151b28")
        draw.text((cx - 38, cy - 14), "VIP PASS", fill="#fef08a", font=_font(_FONT_BOLD, 18))
    elif kind == "pro_gifts":
        # Stylized gift box with ribbon, bow loops & gold GIFT tag
        draw.rounded_rectangle([cx - 46, cy - 16, cx + 46, cy + 46], radius=10, fill="#db2777", outline="#f9a8d4", width=3)
        draw.rounded_rectangle([cx - 52, cy - 28, cx + 52, cy - 8], radius=8, fill="#f472b6", outline="#fbcfe8", width=2)
        draw.rectangle([cx - 9, cy - 28, cx + 9, cy + 46], fill="#facc15")
        draw.ellipse([cx - 26, cy - 48, cx - 2, cy - 26], fill="#facc15", outline="#fef08a", width=2)
        draw.ellipse([cx + 2, cy - 48, cx + 26, cy - 26], fill="#facc15", outline="#fef08a", width=2)
        draw.text((cx - 22, cy + 8), "PRO", fill="#ffffff", font=_font(_FONT_BOLD, 20))
    else:
        r = 52
        draw.arc([cx - r, cy - r, cx + r, cy + r], start=200, end=20, fill="#25f4ee", width=8)
        draw.arc([cx - r + 10, cy - r + 10, cx + r - 10, cy + r - 10], start=20, end=200, fill="#fe2c55", width=8)
        pts = [(cx - 26, cy + 20), (cx + 28, cy - 24)]
        draw.line(pts, fill="#f8fafc", width=6)
        draw.text((cx - 18, cy - 14), "$0", fill="#4ade80", font=_font(_FONT_BOLD, 28))


def generate_promo_card(kind: str) -> Path:
    """Render and cache a 960x540 PNG promotional card for a TikTok reward game."""
    clean_kind = kind if kind in _CARD_SPECS else "slash"
    spec = _CARD_SPECS[clean_kind]
    ADS_DIR.mkdir(parents=True, exist_ok=True)
    out = ADS_DIR / f"promo_{clean_kind}_v1.png"
    if out.exists() and out.stat().st_size > 1000:
        return out

    w, h = 960, 540
    img = Image.new("RGB", (w, h), "#0d111a")
    draw = ImageDraw.Draw(img)

    # Top TikTok dual accent stripe
    draw.rectangle([0, 0, w // 2, 10], fill=spec["accent"])
    draw.rectangle([w // 2, 0, w, 10], fill=spec["accent2"])

    # Main outer card panel
    draw.rounded_rectangle([32, 32, w - 32, h - 32], radius=24, fill="#151b28", outline="#263147", width=2)

    # Top pill badge
    draw.rounded_rectangle([68, 62, 540, 104], radius=20, fill=spec["pill_bg"], outline=spec["accent"], width=2)
    draw.text((88, 73), spec["badge"], fill=spec["accent"], font=_font(_FONT_BOLD, 17))

    # Headline & subheadline
    draw.text((68, 126), spec["title"], fill="#f8fafc", font=_font(_FONT_BOLD, 38))
    draw.text((68, 180), spec["sub"], fill="#cbd5e1", font=_font(_FONT_REG, 22))

    # Emblem badge on upper right
    _draw_game_emblem(draw, clean_kind, w - 145, 132)

    # Three crisp feature tiles
    tile_w = 256
    start_x = 68
    for idx, (label, val_txt, accent) in enumerate(spec["tiles"]):
        x0 = start_x + idx * (tile_w + 28)
        y0, x1, y1 = 246, x0 + tile_w, 376
        draw.rounded_rectangle([x0, y0, x1, y1], radius=16, fill="#0f1522", outline=accent, width=2)
        draw.text((x0 + 20, y0 + 22), label, fill="#94a3b8", font=_font(_FONT_BOLD, 15))
        draw.text((x0 + 20, y0 + 62), val_txt, fill=accent, font=_font(_FONT_BOLD, 28))

    # Bottom high-contrast CTA banner
    draw.rounded_rectangle([68, 408, w - 68, 476], radius=16, fill=spec["pill_bg"], outline=spec["accent2"], width=2)
    draw.text((92, 430), spec["cta"], fill="#f8fafc", font=_font(_FONT_BOLD, 19))

    img.save(out, format="PNG")
    return out
