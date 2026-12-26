"""Check a TikTok sessionid against the web account endpoint."""

from __future__ import annotations

import httpx

UA = (
    "Mozilla/5.0 (Linux; Android 17; Pixel 8 Pro) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36"
)

INFO_URL = "https://www.tiktok.com/passport/web/account/info/"


def check_session(session_id: str, timeout: float = 20.0) -> dict:
    """Return {ok, user_id, screen_name} for a sessionid cookie."""
    sid = (session_id or "").strip()
    if not sid:
        return {"ok": False, "error": "empty"}
    try:
        r = httpx.get(
            INFO_URL,
            headers={"user-agent": UA, "cookie": f"sessionid={sid}"},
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
