import os
import re
import sys
import ytmusicapi


def parse_headers_or_curl(raw: str) -> str:
    raw = raw.strip()
    if not raw:
        return ""

    # If user pasted "Copy as cURL (bash)" or "Copy as cURL (cmd)"
    if raw.lower().startswith("curl "):
        normalized = raw.replace("^\r\n", " ").replace("^\n", " ").replace("^", "").replace("\\\r\n", " ").replace("\\\n", " ")
        headers = re.findall(r"""-H\s+['"]([^'"]+)['"]""", normalized)
        cookies = re.findall(r"""(?:-b|--cookie)\s+['"]([^'"]+)['"]""", normalized)
        for c in cookies:
            headers.append(f"cookie: {c}")
        return "\n".join(h.strip() for h in headers if ":" in h and not h.startswith(":"))

    # If user pasted raw Request Headers from Chrome/Edge/Firefox DevTools
    lines = [
        l.strip()
        for l in raw.splitlines()
        if l.strip() and not l.strip().startswith(("GET ", "POST ", "OPTIONS ", "HTTP/"))
    ]
    cleaned = []
    i = 0
    while i < len(lines):
        l = lines[i]
        if l.startswith(":"):
            i += 1 if ":" in l[1:] else 2
            continue
        if ":" in l:
            cleaned.append(l)
            i += 1
        elif i + 1 < len(lines):
            cleaned.append(f"{l}: {lines[i + 1]}")
            i += 2
        else:
            i += 1
    return "\n".join(cleaned)


def main():
    print("[1/3] Reading headers...", flush=True)
    raw = ""

    # Read from stdin if piped/redirected, otherwise prompt once cleanly
    if not sys.stdin.isatty():
        raw = sys.stdin.read()
    else:
        print("Paste Request Headers (or Copy as cURL) below, then press Enter, then Ctrl+Z, then Enter:", flush=True)
        raw = sys.stdin.read()

    hdr = parse_headers_or_curl(raw)
    if not hdr or "cookie:" not in hdr.lower():
        print("[ERROR] 'cookie:' header nahi mila! F12 -> Network -> browse -> Request Headers copy kar.", flush=True)
        sys.exit(1)

    print("[2/3] Saving browser.json...", flush=True)
    if hasattr(ytmusicapi, "setup_browser"):
        ytmusicapi.setup_browser(filepath="browser.json", headers_raw=hdr)
    else:
        ytmusicapi.setup(filepath="browser.json", headers_raw=hdr)

    print("[3/3] Testing YouTube Music connection...", flush=True)
    yt = ytmusicapi.YTMusic("browser.json")
    liked = yt.get_liked_songs(limit=1)
    print(f"[SUCCESS] Connected! Total liked songs: {liked.get('trackCount')}", flush=True)


if __name__ == "__main__":
    main()