"""Verify a TikTok sessionid cookie or public @username."""

from __future__ import annotations

import json
import re

import httpx

UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)

INFO_URL = "https://www.tiktok.com/passport/web/account/info/"
HANDLE_RE = re.compile(r"^[A-Za-z0-9_.]{2,32}$")
REHYDRATE_RE = re.compile(
    r'<script[^>]+id="__UNIVERSAL_DATA_FOR_REHYDRATION__"[^>]*>(.*?)</script>',
    re.S,
)


def check_session(session_id: str, timeout: float = 20.0) -> dict:
    """Return {ok, user_id, screen_name} for a sessionid cookie."""
    sid = (session_id or "").strip()
    if not sid:
        return {"ok": False, "error": "empty"}
    try:
        r = httpx.get(
            INFO_URL,
            headers={"user-agent": UA, "cookie": f"sessionid={sid}"},
            follow_redirects=True,
            timeout=timeout,
        )
        if r.status_code != 200:
            return {"ok": False, "error": f"http_{r.status_code}"}
        d = r.json().get("data") or {}
        if not d.get("user_id"):
            return {"ok": False, "error": "not_logged_in"}
        return {
            "ok": True,
            "user_id": d.get("user_id_str") or str(d.get("user_id")),
            "screen_name": d.get("screen_name") or "",
        }
    except Exception as exc:
        return {"ok": False, "error": type(exc).__name__}


def extract_handle(raw_username: str) -> str:
    """Extract clean @handle from '@user', 'user', or mobile 'https://www.tiktok.com/@user?_t=...' URL."""
    s = (raw_username or "").strip()
    m = re.search(r"tiktok\.com/@([A-Za-z0-9_.]{2,32})", s, re.I)
    if m:
        return m.group(1)
    if " " in s:
        s = s.split()[0]
    return s.lstrip("@").split("?", 1)[0].split("/", 1)[0].strip()


def check_username(raw_username: str, timeout: float = 15.0) -> dict:
    """Verify a public TikTok @username or profile link exists and extract user_id + nickname."""
    handle = extract_handle(raw_username)
    if not HANDLE_RE.match(handle):
        return {"ok": False, "error": "bad_username"}
    try:
        r = httpx.get(
            f"https://www.tiktok.com/@{handle}",
            headers={"user-agent": UA, "accept-language": "en-US,en;q=0.9"},
            follow_redirects=True,
            timeout=timeout,
        )
        if r.status_code == 404:
            return {"ok": False, "error": "not_found"}
        if r.status_code != 200:
            return {"ok": False, "error": f"http_{r.status_code}"}

        m = REHYDRATE_RE.search(r.text)
        if m:
            try:
                data = json.loads(m.group(1))
                scope = data.get("__DEFAULT_SCOPE__", {})
                detail = scope.get("webapp.user-detail") or {}
                user = (detail.get("userInfo") or {}).get("user") or {}
                if user.get("uniqueId"):
                    return {
                        "ok": True,
                        "username": user.get("uniqueId"),
                        "user_id": str(user.get("id") or ""),
                        "screen_name": user.get("nickname") or user.get("uniqueId"),
                    }
            except Exception:
                pass

        if f'"uniqueId":"{handle}"' in r.text or f'"uniqueId": "{handle}"' in r.text:
            return {"ok": True, "username": handle, "user_id": "", "screen_name": handle}
        return {"ok": False, "error": "not_found"}
    except Exception as exc:
        return {"ok": False, "error": type(exc).__name__}
