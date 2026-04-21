#!/usr/bin/env python3
"""Minimal static website mirroring utility.

This tool fetches the page HTML and linked CSS/JS/image assets with same-origin URLs.
"""

from __future__ import annotations

import argparse
import pathlib
import re
import urllib.parse
import urllib.request

ASSET_RE = re.compile(r"(?:href|src)=['\"]([^'\"]+)['\"]", re.IGNORECASE)


def fetch(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return resp.read()


def normalize(base: str, link: str) -> str:
    return urllib.parse.urljoin(base, link)


def same_origin(a: str, b: str) -> bool:
    pa, pb = urllib.parse.urlparse(a), urllib.parse.urlparse(b)
    return (pa.scheme, pa.netloc) == (pb.scheme, pb.netloc)


def local_path(out: pathlib.Path, root: str, target: str) -> pathlib.Path:
    parsed = urllib.parse.urlparse(target)
    path = parsed.path or "/"
    if path.endswith("/"):
        path += "index.html"
    if parsed.query:
        safe_q = re.sub(r"[^a-zA-Z0-9._-]", "_", parsed.query)
        path = f"{path}__q_{safe_q}"
    rel = path.lstrip("/")
    return out / rel


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", required=True)
    parser.add_argument("--out", default="extracted_site")
    args = parser.parse_args()

    root_url = args.url
    out_dir = pathlib.Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    html = fetch(root_url)
    index_path = out_dir / "index.html"
    index_path.write_bytes(html)

    text = html.decode("utf-8", errors="ignore")
    links = {normalize(root_url, m.group(1)) for m in ASSET_RE.finditer(text)}

    downloaded = 0
    for link in sorted(links):
        if not link.startswith(("http://", "https://")):
            continue
        if not same_origin(root_url, link):
            continue
        try:
            data = fetch(link)
        except Exception:
            continue
        target_path = local_path(out_dir, root_url, link)
        target_path.parent.mkdir(parents=True, exist_ok=True)
        target_path.write_bytes(data)
        downloaded += 1

    print(f"Saved HTML -> {index_path}")
    print(f"Downloaded same-origin assets: {downloaded}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
