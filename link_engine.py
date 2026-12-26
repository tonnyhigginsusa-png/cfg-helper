"""Link resolver.

Builds the landing link for a claim code and validates its shape.
The host and path segments are read from the environment so the code
itself stays neutral — nothing in this file names a product.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from urllib.parse import quote, unquote, urlencode

import httpx

from config import CONFIG

UA = (
    "Mozilla/5.0 (Linux; Android 17; Pixel 8 Pro) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36"
)

CODE_RE = re.compile(r"^[A-Za-z0-9_-]{4,40}$")


@dataclass
class VerifyResult:
    ok: bool
    code: str
    label: str | None = None
    reason: str | None = None


def normalize_code(raw: str) -> str:
    return re.sub(r"\s+", "", (raw or "").strip())


def valid_code(raw: str) -> bool:
    return bool(CODE_RE.match(normalize_code(raw)))


LINK_HINT_RE = re.compile(r"(?:tiktok\.com|vm\.tiktok\.com|vm\.tiktok|douyin\.com|v\.dl|\\w+://)", re.I)
EMBED_RE = re.compile(r"share_invite_code(?:%3D|=)([A-Za-z0-9_-]{4,40})", re.I)
QUERY_CODE_RE = re.compile(r"[?&](?:invite_code|share_invite_code|inviteCode)=([A-Za-z0-9_-]{4,40})", re.I)


def looks_like_link(text: str) -> bool:
    t = text or ""
    return "http" in t.lower() or "tiktok.com" in t.lower() or "vm.tiktok" in t.lower() or "/d/1/" in t


def code_from_text(text: str) -> str | None:
    """Pull a code out of a pasted link, or accept a bare code.

    Handles:
      * share-page URLs with ?invite_code=...
      * redirect links (tiktok.com/d/1/XXXX/) — caller follows the redirect
      * page bodies that embed share_invite_code%3D...
      * a plain code
    """
    t = (text or "").strip()
    if not t:
        return None
    # bare code
    if not looks_like_link(t) and valid_code(t):
        return normalize_code(t)
    # query params first
    m = QUERY_CODE_RE.search(t)
    if m:
        return m.group(1)
    # embedded (url-encoded) inside the pasted URL
    m = EMBED_RE.search(t)
    if m:
        return m.group(1)
    # urlencoded form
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


class LinkResolver:
    def __init__(self, timeout: float | None = None):
        self.timeout = timeout or CONFIG.tt_timeout

    async def verify_code(self, code: str) -> VerifyResult:
        code = normalize_code(code)
        if not valid_code(code):
            return VerifyResult(False, code, reason="bad_format")
        url = share_url(code)
        try:
            async with httpx.AsyncClient(timeout=self.timeout, follow_redirects=True) as cli:
                r = await cli.get(url, headers={"user-agent": UA})
            if r.status_code != 200:
                return VerifyResult(False, code, reason=f"http_{r.status_code}")
            if not re.search(CONFIG.q_mode_val + "|" + CONFIG.path_landing.split("/")[-1], r.text):
                return VerifyResult(False, code, reason="not_landing")
            return VerifyResult(True, code)
        except httpx.HTTPError as exc:
            return VerifyResult(False, code, reason=f"net:{type(exc).__name__}")

    async def extract_from_link(self, text: str) -> VerifyResult:
        """Given a link or bare code, return the resolved code."""
        code = code_from_text(text)
        if code:
            return VerifyResult(True, code)
        # need a network fetch: follow redirects and look for the code
        if not looks_like_link(text):
            return VerifyResult(False, "", reason="bad_input")
        url = text.strip()
        if not url.lower().startswith("http"):
            url = "https://" + url
        try:
            async with httpx.AsyncClient(timeout=self.timeout, follow_redirects=True) as cli:
                r = await cli.get(url, headers={"user-agent": UA})
            body = r.text
            # check final url + body for share_invite_code
            for blob in (str(r.url), body):
                for rx in (QUERY_CODE_RE, EMBED_RE):
                    m = rx.search(blob)
                    if m:
                        return VerifyResult(True, m.group(1))
            return VerifyResult(False, "", reason="no_code_in_link")
        except httpx.HTTPError as exc:
            return VerifyResult(False, "", reason=f"net:{type(exc).__name__}")

    async def close(self) -> None:
        return None
