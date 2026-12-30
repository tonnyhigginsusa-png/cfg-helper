"""Dynamic studio-styled PNG promotional ad and news cards for TikTok reward mini-games."""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

import ai_art_pack

ADS_DIR = Path(__file__).resolve().parent / "assets" / "ads"
ASSETS_DIR = Path(__file__).resolve().parent / "assets"
GAME_KINDS = ("pro_gifts", "spinner", "tree", "ticket", "slash")
NEWS_KINDS = ("news_pro", "news_tips", "news_midnight", "news_weekly")

_AI_HERO_MAP = {
    "welcome": "ai_welcome.jpg",
    "pro_gifts": "ai_pro_gifts.jpg",
    "spinner": "ai_games_play.jpg",
    "tree": "ai_games_play.jpg",
    "ticket": "ai_winners.jpg",
    "slash": "ai_welcome.jpg",
    "news_pro": "ai_pro_gifts.jpg",
    "news_tips": "ai_welcome.jpg",
    "news_midnight": "ai_games_play.jpg",
    "news_weekly": "ai_winners.jpg",
}

_FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
_FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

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

_NEWS_SPECS = {
    "news_pro": {
        "emblem": "pro_gifts",
        "badge": "COMMUNITY NEWS  •  TIKTOK PRO UPDATE",
        "title": "TikTok Pro Gift Links Now Supported!",
        "sub": "Paste pro.tiktok.com links alongside Slash, Tree & Spinner",
        "accent": "#f472b6",
        "accent2": "#25f4ee",
        "pill_bg": "#261529",
        "tiles": [
            ("TIKTOK PRO", "Echo Dot • AirPods", "#f472b6"),
            ("SKINCARE", "Medicube • Gifts", "#38bdf8"),
            ("QUEUE", "Auto-Detected", "#4ade80"),
        ],
        "cta": "TAP PASTE MY LINK BELOW -> DROP ANY TIKTOK REWARD LINK NOW",
    },
    "news_tips": {
        "emblem": "slash",
        "badge": "EXPERT WINNING GUIDE  •  FINISH FASTER",
        "title": "3 Easy Secrets to Hit $0 Today",
        "sub": "Why smart members finish smaller carts twice as fast",
        "accent": "#25f4ee",
        "accent2": "#4ade80",
        "pill_bg": "#0f2928",
        "tiles": [
            ("SWEET SPOT", "Pick < $100 Cart", "#4ade80"),
            ("BEST SETUP", "Phone App • No VPN", "#25f4ee"),
            ("CLAIM RULE", "48h After $0", "#fbbf24"),
        ],
        "cta": "HELP 2-3 USERS DAILY -> YOUR TRUST & QUEUE PRIORITY RISE",
    },
    "news_midnight": {
        "emblem": "spinner",
        "badge": "DAILY RESET ALERT  •  12:00 AM EST",
        "title": "Midnight Reset Unlocks Fresh Clicks!",
        "sub": "Counters clear every night — grab open queues first",
        "accent": "#fbbf24",
        "accent2": "#f43f5e",
        "pill_bg": "#2b2010",
        "tiles": [
            ("DAILY RESET", "00:00 EST / NY", "#fbbf24"),
            ("SPINS + TREE", "Fresh Quota", "#f43f5e"),
            ("NOTIFIED", "Auto Wakeup", "#25f4ee"),
        ],
        "cta": "DON'T MISS OPEN LINKS -> TAP HELP SOMEONE IN 1 CLICK",
    },
    "news_weekly": {
        "emblem": "ticket",
        "badge": "LIVE COMMUNITY BULLETIN  •  24/7 ACTIVE",
        "title": "Active Draws, Proofs & Multi-Game Queue",
        "sub": "Verified winners + top helpers boosted every round",
        "accent": "#a855f7",
        "accent2": "#4ade80",
        "pill_bg": "#1e1633",
        "tiles": [
            ("5 GAMES", "All Links Open", "#c084fc"),
            ("8 LANGUAGES", "100% Translated", "#4ade80"),
            ("SAFE QUEUE", "Anti-Cheat 24/7", "#38bdf8"),
        ],
        "cta": "INVITE 1 REAL FRIEND -> UNLOCK BONUS PRIORITY POINTS",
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
        draw.line([(cx - 26, cy + 20), (cx + 28, cy - 24)], fill="#f8fafc", width=6)
        draw.text((cx - 18, cy - 14), "$0", fill="#4ade80", font=_font(_FONT_BOLD, 28))


def _render_card(out: Path, spec: dict, emblem_kind: str) -> Path:
    """Shared card renderer used by both promo AD cards and news bulletin cards."""
    ADS_DIR.mkdir(parents=True, exist_ok=True)
    if out.exists() and out.stat().st_size > 1000:
        return out

    w, h = 960, 540
    img = Image.new("RGB", (w, h), "#0d111a")
    draw = ImageDraw.Draw(img)

    draw.rectangle([0, 0, w // 2, 10], fill=spec["accent"])
    draw.rectangle([w // 2, 0, w, 10], fill=spec["accent2"])
    draw.rounded_rectangle([32, 32, w - 32, h - 32], radius=24, fill="#151b28", outline="#263147", width=2)

    draw.rounded_rectangle([68, 62, 570, 104], radius=20, fill=spec["pill_bg"], outline=spec["accent"], width=2)
    draw.text((88, 73), spec["badge"], fill=spec["accent"], font=_font(_FONT_BOLD, 17))

    draw.text((68, 126), spec["title"], fill="#f8fafc", font=_font(_FONT_BOLD, 34))
    draw.text((68, 180), spec["sub"], fill="#cbd5e1", font=_font(_FONT_REG, 21))
    _draw_game_emblem(draw, emblem_kind, w - 145, 132)

    tile_w = 256
    start_x = 68
    for idx, (label, val_txt, accent) in enumerate(spec["tiles"]):
        x0 = start_x + idx * (tile_w + 28)
        y0, x1, y1 = 246, x0 + tile_w, 376
        draw.rounded_rectangle([x0, y0, x1, y1], radius=16, fill="#0f1522", outline=accent, width=2)
        draw.text((x0 + 20, y0 + 22), label, fill="#94a3b8", font=_font(_FONT_BOLD, 15))
        draw.text((x0 + 20, y0 + 62), val_txt, fill=accent, font=_font(_FONT_BOLD, 25))

    draw.rounded_rectangle([68, 408, w - 68, 476], radius=16, fill=spec["pill_bg"], outline=spec["accent2"], width=2)
    draw.text((92, 430), spec["cta"], fill="#f8fafc", font=_font(_FONT_BOLD, 19))

    img.save(out, format="PNG")
    return out


def generate_promo_card(kind: str) -> Path:
    """Render and cache a 960x540 PNG promotional card for a TikTok reward game."""
    clean_kind = kind if kind in _CARD_SPECS else "slash"
    return _render_card(ADS_DIR / f"promo_{clean_kind}_v1.png", _CARD_SPECS[clean_kind], clean_kind)


def generate_news_card(kind: str) -> Path:
    """Render and cache a 960x540 PNG illustrated community news card."""
    clean_kind = kind if kind in _NEWS_SPECS else "news_pro"
    spec = _NEWS_SPECS[clean_kind]
    return _render_card(ADS_DIR / f"{clean_kind}_v1.png", spec, spec["emblem"])


def promo_hero_image(kind: str) -> Path:
    """Return high-craft AI-generated celebration artwork if present, else dynamic PIL card."""
    ai_art_pack.ensure_ai_assets()
    clean_kind = kind if kind in _CARD_SPECS else "slash"
    fname = _AI_HERO_MAP.get(clean_kind)
    if fname:
        p = ASSETS_DIR / fname
        if p.exists() and p.stat().st_size > 5000:
            return p
    return generate_promo_card(clean_kind)


def news_hero_image(kind: str) -> Path:
    """Return AI-generated motivational artwork for news bulletins, else dynamic PIL card."""
    ai_art_pack.ensure_ai_assets()
    clean_kind = kind if kind in _NEWS_SPECS else "news_pro"
    fname = _AI_HERO_MAP.get(clean_kind)
    if fname:
        p = ASSETS_DIR / fname
        if p.exists() and p.stat().st_size > 5000:
            return p
    return generate_news_card(clean_kind)
