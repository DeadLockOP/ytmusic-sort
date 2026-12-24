from pathlib import Path
from ytmusicapi import YTMusic

BROWSER_FILE = Path("browser.json")


def get_ytmusic_client() -> YTMusic:
    if BROWSER_FILE.exists():
        return YTMusic(str(BROWSER_FILE))
    raise FileNotFoundError("browser.json not found! Run refresh_auth.bat first.")