#!/usr/bin/env python3
"""Serve the built packs for download (dev convenience).

    python serve_downloads.py [port]

Landing page at / lists every file in releases/ with a direct download link; the files
themselves are served with Content-Disposition so clicking them saves the pack.
"""

from __future__ import annotations

import html
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import unquote

ROOT = os.path.dirname(os.path.abspath(__file__))
RELEASES = os.path.join(ROOT, "releases")
PREVIEW = os.path.join(ROOT, "preview")

MIME = {
    ".zip": "application/zip",
    ".mcpack": "application/octet-stream",
    ".mcaddon": "application/octet-stream",
    ".png": "image/png",
    ".md": "text/markdown; charset=utf-8",
    ".txt": "text/plain; charset=utf-8",
}

DESCRIPTIONS = {
    "AzyronPvP-1.0.0-Java.zip": "Minecraft Java Edition 1.21 – 1.21.11 / 26.x · drop into .minecraft/resourcepacks/",
    "AzyronPvP-1.0.0-Bedrock.mcpack": "Bedrock / PE · open with Minecraft, then Settings → Global Resources → Activate",
}


def _listing() -> bytes:
    rows = []
    for name in sorted(os.listdir(RELEASES)):
        path = os.path.join(RELEASES, name)
        if not os.path.isfile(path):
            continue
        size = os.path.getsize(path)
        desc = DESCRIPTIONS.get(name, "")
        rows.append(
            f'<li><a class="dl" href="/download/{html.escape(name)}">{html.escape(name)}</a>'
            f'<span class="size">{size / 1e6:.2f} MB</span>'
            f'<p>{html.escape(desc)}</p></li>'
        )
    shots = ""
    for shot, caption in (("check_transparent_inventory.png", "Transparent inventory over the world"),
                          ("check_icon_and_mace.png", "Pack icon · 3D mace atlas · showcase icons")):
        if os.path.isfile(os.path.join(PREVIEW, shot)):
            shots += (f'<figure><a href="/preview/{shot}"><img src="/preview/{shot}" alt=""></a>'
                      f'<figcaption>{html.escape(caption)}</figcaption></figure>')
    body = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Azyron PvP — downloads</title>
<style>
 :root {{ color-scheme: dark; }}
 body {{ margin: 0; padding: 2.2rem 1.2rem 3rem; background: #10131a;
        color: #e7ecf3; font: 16px/1.55 ui-sans-serif, system-ui, sans-serif; }}
 main {{ max-width: 780px; margin: 0 auto; }}
 h1 {{ font-size: 1.7rem; margin: 0 0 .3rem; letter-spacing: .01em; }}
 .sub {{ color: #9fb0c6; margin: 0 0 1.8rem; }}
 ul {{ list-style: none; padding: 0; margin: 0 0 2rem; }}
 li {{ background: #171c26; border: 1px solid #263041; border-radius: 12px;
       padding: .9rem 1.1rem; margin-bottom: .8rem; }}
 li p {{ margin: .35rem 0 0; color: #9fb0c6; font-size: .88rem; }}
 .dl {{ color: #6fe3c9; font-weight: 600; text-decoration: none; font-size: 1.02rem; }}
 .dl:hover {{ text-decoration: underline; }}
 .size {{ float: right; color: #7d8ca3; font-size: .85rem; }}
 figure {{ margin: 0 0 1.4rem; }}
 img {{ width: 100%; border-radius: 10px; border: 1px solid #263041; image-rendering: pixelated; }}
 figcaption {{ color: #7d8ca3; font-size: .82rem; margin-top: .4rem; }}
 code {{ background: #1b2130; padding: .1rem .35rem; border-radius: 5px; font-size: .85em; }}
</style></head>
<body><main>
<h1>Azyron PvP <span style="color:#6fe3c9">v1.0.0</span></h1>
<p class="sub">Animated PvP resource pack for Java and Bedrock · {len(rows)} downloads ready</p>
<ul>{''.join(rows)}</ul>
{shots}
<p class="sub">Java: unzip not required — put the .zip into <code>.minecraft/resourcepacks/</code>.
Bedrock: open the .mcpack with Minecraft.</p>
</main></body></html>"""
    return body.encode()


class Handler(BaseHTTPRequestHandler):
    server_version = "AzyronPacks/1.0"

    def log_message(self, fmt: str, *args) -> None:  # keep the log readable
        sys.stderr.write("%s %s\n" % (self.address_string(), fmt % args))

    def _send_file(self, path: str, download: bool) -> None:
        if not os.path.isfile(path):
            self.send_error(404)
            return
        ext = os.path.splitext(path)[1].lower()
        with open(path, "rb") as fh:
            data = fh.read()
        self.send_response(200)
        self.send_header("Content-Type", MIME.get(ext, "application/octet-stream"))
        self.send_header("Content-Length", str(len(data)))
        if download:
            self.send_header("Content-Disposition", f'attachment; filename="{os.path.basename(path)}"')
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self) -> None:  # noqa: N802
        path = unquote(self.path.split("?", 1)[0])
        if path in ("/", "/index.html"):
            body = _listing()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif path.startswith("/download/"):
            name = os.path.basename(path)
            self._send_file(os.path.join(RELEASES, name), download=True)
        elif path.startswith("/preview/"):
            self._send_file(os.path.join(PREVIEW, os.path.basename(path)), download=False)
        elif path == "/README.md":
            self._send_file(os.path.join(ROOT, "README.md"), download=False)
        else:
            self.send_error(404)


def main() -> None:
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    server = ThreadingHTTPServer(("0.0.0.0", port), Handler)
    print(f"serving {RELEASES} on http://0.0.0.0:{port}", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
