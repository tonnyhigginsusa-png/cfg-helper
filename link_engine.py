"""Link resolver.

Builds the landing link for a claim code and validates its shape.
The host and path segments are read from the environment so the code
itself stays neutral — nothing in this file names a product.
"""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from urllib.parse import parse_qs, quote, unquote, urlencode, urljoin, urlparse

import httpx

from config import CONFIG

UA = (
    "Mozilla/5.0 (Linux; Android 14; Pixel 8 Pro) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36"
)

CODE_RE = re.compile(r"^[A-Za-z0-9_-]{4,40}$")
EMBED_RE = re.compile(r"share_invite_code(?:%3D|=)([A-Za-z0-9_-]{4,40})", re.I)
QUERY_CODE_RE = re.compile(r"[?&](?:invite_code|share_invite_code|inviteCode)=([A-Za-z0-9_-]{4,40})", re.I)
URL_EXTRACT_RE = re.compile(r"(https?://[^\s<>\"']+)", re.I)


@dataclass
class VerifyResult:
    ok: bool
    code: str
    label: str | None = None
    reason: str | None = None
    sharer_id: str | None = None
    game_kind: str = "slash"


def detect_game_kind(url: str, landing_url: str = "") -> str:
    """Classify a TikTok / TikTok Pro reward URL into pro_gifts|spinner|tree|ticket|slash."""
    combined = f"{url or ''} {landing_url or ''}".lower()
    if "pro.tiktok.com" in combined:
        return "pro_gifts"
    if any(k in combined for k in ("spin", "wheel", "lucky")):
        return "spinner"
    if any(k in combined for k in ("tree", "water", "fruit", "plant")):
        return "tree"
    if any(k in combined for k in ("purple_ticket", "ticket", "coupon", "shop_reward")):
        return "ticket"
    return "slash"


def normalize_code(raw: str) -> str:
    return re.sub(r"\s+", "", (raw or "").strip())


def valid_code(raw: str) -> bool:
    return bool(CODE_RE.match(normalize_code(raw)))


def _base_domain() -> str:
    host = (urlparse(CONFIG.web_base).hostname or "").lower()
    return host[4:] if host.startswith("www.") else host


def _domain_matches(url: str) -> bool:
    base = _base_domain()
    if not base:
        return False
    host = (urlparse(url).hostname or "").lower()
    return host == base or host.endswith("." + base)


def extract_first_url(text: str) -> str | None:
    """Pull the first URL out of mobile share-sheet text (e.g. 'Check this! https://...')."""
    raw = (text or "").strip()
    if not raw:
        return None
    m = URL_EXTRACT_RE.search(raw)
    if m:
        return m.group(1).rstrip(").,!?:;\"'")
    base = _base_domain()
    if base and base in raw.lower():
        for tok in raw.split():
            if base in tok.lower():
                clean = tok.rstrip(").,!?:;\"'")
                return clean if clean.lower().startswith(("http://", "https://")) else "https://" + clean
    return None


def looks_like_link(text: str) -> bool:
    t = (text or "").strip().lower()
    if not t:
        return False
    base = _base_domain()
    return "http://" in t or "https://" in t or "/d/1/" in t or (bool(base) and base in t)


def stable_link_key(url: str) -> str:
    """Deterministic short key for a share link when no invite_code is returned."""
    m = re.search(r"/d/1/([A-Za-z0-9_-]{4,40})", url)
    base = m.group(1) if m else urlparse(url.strip()).path.rstrip("/") or url.strip()
    h = hashlib.sha1(base.encode()).hexdigest()[:12]
    return f"L{h}"


def code_from_text(text: str) -> str | None:
    """Pull a code out of a pasted link, or accept a bare code."""
    t = (text or "").strip()
    if not t:
        return None
    if not looks_like_link(t) and valid_code(t):
        return normalize_code(t)
    m = QUERY_CODE_RE.search(t)
    if m:
        return m.group(1)
    m = EMBED_RE.search(t)
    if m:
        return m.group(1)
    tu = unquote(t)
    m = QUERY_CODE_RE.search(tu) or EMBED_RE.search(tu)
    if m:
        return m.group(1)
    return None


def share_url(code: str, region: str = "US") -> str:
    """Assemble the landing URL that credits `code`."""
    q = urlencode(
        {
            CONFIG.q_mode_key: CONFIG.q_mode_val,
            "invite_code": code,
            "region": region,
            "share_scene": "10002",
            "ug_launch_category": "referral",
            "share_time": "0",
        }
    )
    return f"{CONFIG.web_base}{CONFIG.path_landing}?{q}"


def app_deeplink(code: str) -> str:
    """In-app deep link with the code preloaded."""
    inner = quote(
        f"{CONFIG.q_page_key}={CONFIG.q_page_val}&invite_code={quote(code)}",
        safe="",
    )
    return f"{CONFIG.deeplink_scheme}://{CONFIG.deeplink_host}/?{inner}"


def _landing_matched(final_url: str, body: str) -> bool:
    parsed = urlparse(final_url)
    path_l = (parsed.path or "").lower()
    query_l = (parsed.query or "").lower()
    if CONFIG.path_landing and CONFIG.path_landing in parsed.path:
        return True
    # Accept all TikTok / TikTok Pro reward & referral mini-games (Pro Gifts, Slash, Spinner, Tree, Purple Ticket)
    if "pro.tiktok.com" in (parsed.hostname or "").lower() and len(path_l) > 1:
        return True
    if any(p in path_l for p in ("/ug/incentive/", "/d/1/", "/t/", "/purple_ticket", "/reward", "/spin", "/tree")):
        return True
    if any(q in query_l for q in ("incentive_redirect=", "ug_launch_category=", "share_invite_code=", "invite_code=", "cut_price", "purple_ticket")):
        return True
    markers = [x for x in (CONFIG.q_mode_val, CONFIG.path_landing.split("/")[-1]) if x]
    return any(m in body for m in markers)


class LinkResolver:
    def __init__(self, timeout: float | None = None):
        self.timeout = timeout or CONFIG.tt_timeout

    async def _safe_get_following_domain(self, cli: httpx.AsyncClient, url: str, max_hops: int = 5) -> httpx.Response | None:
        cur = url
        for _ in range(max_hops):
            if not _domain_matches(cur):
                return None
            r = await cli.get(cur, headers={"user-agent": UA}, follow_redirects=False)
            if r.status_code in (301, 302, 303, 307, 308) and r.headers.get("location"):
                cur = urljoin(cur, r.headers["location"])
                continue
            return r
        return None

    async def verify_code(self, code: str) -> VerifyResult:
        code = normalize_code(code)
        if not valid_code(code):
            return VerifyResult(False, code, reason="bad_format")
        if not CONFIG.web_base:
            return VerifyResult(False, code, reason="unconfigured")
        url = share_url(code)
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as cli:
                r = await self._safe_get_following_domain(cli, url)
            if r is None:
                return VerifyResult(False, code, reason="wrong_domain")
            if r.status_code != 200:
                return VerifyResult(False, code, reason=f"http_{r.status_code}")
            if not _landing_matched(str(r.url), r.text):
                return VerifyResult(False, code, reason="not_landing")
            return VerifyResult(True, code)
        except httpx.HTTPError as exc:
            return VerifyResult(False, code, reason=f"net:{type(exc).__name__}")

    async def _check_share_page(self, cli: httpx.AsyncClient, final_url: str) -> VerifyResult | None:
        if not CONFIG.api_share_page or not CONFIG.web_base:
            return None
        parsed = urlparse(final_url)
        if CONFIG.path_landing and CONFIG.path_landing not in parsed.path:
            return None
        qs = {k: v[0] for k, v in parse_qs(parsed.query).items() if v}
        if not qs:
            return None
        if CONFIG.q_mode_key and CONFIG.q_mode_val:
            qs[CONFIG.q_mode_key] = CONFIG.q_mode_val
        api_url = f"{CONFIG.web_base}{CONFIG.api_share_page}"
        r = await cli.get(api_url, params=qs, headers={"user-agent": UA}, follow_redirects=False)
        if r.status_code != 200:
            return None
        try:
            j = r.json()
        except ValueError:
            return None
        if j.get("err_no") != 0:
            return None
        d = j.get("data") or {}
        if d.get("is_active") is False:
            return VerifyResult(False, "", reason="link_inactive")
        inv_code = normalize_code(str(d.get("invite_code") or ""))
        label = str(((d.get("user_info") or {}).get("name")) or "").strip() or None
        sharer_id = str(qs.get("sec_user_id") or qs.get("user_id") or "").strip() or None
        if inv_code and valid_code(inv_code):
            return VerifyResult(True, inv_code, label=label, sharer_id=sharer_id)
        return VerifyResult(True, "", label=label, sharer_id=sharer_id)

    async def extract_from_link(self, text: str) -> VerifyResult:
        """Resolve a pasted link or share-sheet text and verify it via the share API."""
        raw = (text or "").strip()
        if not raw:
            return VerifyResult(False, "", reason="bad_input")
        if not looks_like_link(raw):
            code = code_from_text(raw)
            if code:
                return VerifyResult(True, code, reason="bare_code")
            return VerifyResult(False, "", reason="bad_input")

        url = extract_first_url(raw) or (raw if raw.lower().startswith(("http://", "https://")) else "https://" + raw)
        if not _domain_matches(url):
            return VerifyResult(False, "", reason="wrong_domain")

        inline_code = code_from_text(url)
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as cli:
                r = await self._safe_get_following_domain(cli, url)
                if r is None:
                    return VerifyResult(False, "", reason="wrong_domain")
                final_url = str(r.url)
                if not _domain_matches(final_url):
                    return VerifyResult(False, "", reason="wrong_domain")
                gk = detect_game_kind(url, final_url)

                api_res = await self._check_share_page(cli, final_url)
                if api_res is not None:
                    if not api_res.ok:
                        return api_res
                    code = api_res.code or inline_code or code_from_text(final_url) or stable_link_key(url)
                    return VerifyResult(True, code, label=api_res.label, sharer_id=api_res.sharer_id, game_kind=gk)

                if not _landing_matched(final_url, r.text):
                    if r.status_code in (403, 429) and ("/d/1/" in url or "/t/" in url):
                        return VerifyResult(True, inline_code or stable_link_key(url), game_kind=gk)
                    return VerifyResult(False, "", reason="not_referral_link")

                fqs = {k: v[0] for k, v in parse_qs(urlparse(final_url).query).items() if v}
                fb_sharer = str(fqs.get("sec_user_id") or fqs.get("user_id") or "").strip() or None
                for blob in (final_url, r.text):
                    for rx in (QUERY_CODE_RE, EMBED_RE):
                        m = rx.search(blob)
                        if m:
                            return VerifyResult(True, m.group(1), sharer_id=fb_sharer, game_kind=gk)
                return VerifyResult(True, inline_code or stable_link_key(url), sharer_id=fb_sharer, game_kind=gk)
        except httpx.HTTPError as exc:
            if "/d/1/" in url or "/t/" in url:
                return VerifyResult(True, inline_code or stable_link_key(url), game_kind=detect_game_kind(url))
            return VerifyResult(False, "", reason=f"net:{type(exc).__name__}")

    async def close(self) -> None:
        return None
