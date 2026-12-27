"""Lightweight asyncio click-out tracker & deep-link bridge.

When `TRACKER_BASE_URL` is configured (e.g. https://slash.example.com), task
messages link to `{TRACKER_BASE_URL}/go/<hmac-token>`. Tapping the link records
`assignments.clicked_at` in SQLite and serves an instant mobile bridge that
attempts the native deep link (`app_deeplink`) with automatic HTTPS fallback.
"""

from __future__ import annotations

import asyncio
import hashlib
import hmac
import html
import json
import logging

import db
import link_engine
from config import CONFIG

log = logging.getLogger("tracker")


def _secret() -> bytes:
    return hashlib.sha256(f"trk:{CONFIG.bot_token}".encode()).digest()


def sign_token(assignment_id: int) -> str:
    msg = str(int(assignment_id)).encode()
    sig = hmac.new(_secret(), msg, hashlib.sha256).hexdigest()[:16]
    return f"{int(assignment_id)}.{sig}"


def verify_token(token: str) -> int | None:
    parts = (token or "").strip().split(".", 1)
    if len(parts) != 2 or not parts[0].isdigit():
        return None
    aid = int(parts[0])
    expected = sign_token(aid)
    if hmac.compare_digest(f"{parts[0]}.{parts[1]}", expected):
        return aid
    return None


def tracker_url(assignment_id: int) -> str | None:
    base = CONFIG.tracker_base_url
    if not base:
        return None
    return f"{base}/go/{sign_token(assignment_id)}"


def _render_bridge_html(code: str, web_url: str, deep_url: str) -> bytes:
    w_js = json.dumps(web_url)
    d_js = json.dumps(deep_url)
    w_html = html.escape(web_url)
    d_html = html.escape(deep_url)
    c_html = html.escape(code)
    page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Opening Task…</title>
<style>
  body{{margin:0;min-height:100vh;display:flex;align-items:center;justify-content:center;
  background:#0f1117;color:#f3f4f6;font-family:system-ui,-apple-system,sans-serif;padding:24px}}
  .card{{max-width:420px;width:100%;background:#181b24;border:1px solid #2b3040;
  border-radius:16px;padding:24px;text-align:center;box-shadow:0 12px 32px rgba(0,0,0,.4)}}
  .btn{{display:block;margin:14px 0;padding:14px 18px;border-radius:12px;
  text-decoration:none;font-weight:700;font-size:16px}}
  .primary{{background:linear-gradient(90deg,#25f4ee,#fe2c55);color:#0b0d12}}
  .sec{{background:#242938;color:#e5e7eb}}
  .muted{{font-size:13px;color:#9ca3af;margin-top:10px}}
</style>
</head>
<body>
  <div class="card">
    <h2>Opening TikTok Task…</h2>
    <p class="muted">Code: <code>{c_html}</code> · Opening TikTok on your phone.</p>
    <a class="btn primary" href="{w_html}">📲 Open in TikTok App</a>
    <a class="btn sec" href="{d_html}">⚡ Direct App Fallback</a>
    <p class="muted">After slashing in TikTok, switch back to Telegram and tap <b>✅ I helped</b>.</p>
  </div>
<script>
  setTimeout(function() {{ window.location.replace({w_js}); }}, 250);
</script>
</body>
</html>"""
    return page.encode("utf-8")


async def _handle_client(reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
    try:
        line = await asyncio.wait_for(reader.readline(), timeout=5.0)
        req = line.decode("utf-8", errors="replace").strip()
        while True:
            hdr = await asyncio.wait_for(reader.readline(), timeout=2.0)
            if not hdr or hdr in (b"\r\n", b"\n"):
                break
        parts = req.split()
        path = parts[1].split("?", 1)[0] if len(parts) >= 2 else "/"

        if path == "/health":
            body = b'{"ok":true}'
            writer.write(
                b"HTTP/1.1 200 OK\r\nContent-Type: application/json\r\n"
                + f"Content-Length: {len(body)}\r\nConnection: close\r\n\r\n".encode()
                + body
            )
        elif path.startswith("/go/"):
            tok = path[4:]
            aid = verify_token(tok)
            info = db.mark_assignment_clicked(aid) if aid is not None else None
            if not info:
                body = b"<h1>Task expired or invalid link.</h1>"
                writer.write(
                    b"HTTP/1.1 404 Not Found\r\nContent-Type: text/html; charset=utf-8\r\n"
                    + f"Content-Length: {len(body)}\r\nConnection: close\r\n\r\n".encode()
                    + body
                )
            else:
                web_url = info["link"] or link_engine.share_url(info["code"])
                deep_url = link_engine.app_deeplink(info["code"])
                body = _render_bridge_html(info["code"], web_url, deep_url)
                writer.write(
                    b"HTTP/1.1 200 OK\r\nContent-Type: text/html; charset=utf-8\r\n"
                    + f"Content-Length: {len(body)}\r\nCache-Control: no-store\r\nConnection: close\r\n\r\n".encode()
                    + body
                )
        else:
            body = b"OK"
            writer.write(
                b"HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\n"
                + f"Content-Length: {len(body)}\r\nConnection: close\r\n\r\n".encode()
                + body
            )
        await writer.drain()
    except Exception:
        pass
    finally:
        try:
            writer.close()
            await writer.wait_closed()
        except Exception:
            pass


async def start_tracker() -> asyncio.AbstractServer | None:
    try:
        srv = await asyncio.start_server(_handle_client, "127.0.0.1", CONFIG.tracker_port)
        log.info("click tracker listening on 127.0.0.1:%s", CONFIG.tracker_port)
        return srv
    except OSError as exc:
        log.warning("click tracker could not bind port %s: %s", CONFIG.tracker_port, exc)
        return None
