import argparse
import json
import sys
from pathlib import Path

from app.auth import get_ytmusic_client
from app.classifier import TrackClassifier
from app.database import CacheDB
from app.models import AppConfig, ClassificationResult
from app.sync_engine import SyncEngine

sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def print_row(idx: int, total: int, r: ClassificationResult) -> None:
    artists_str = ", ".join(r.artists) or "Unknown"
    targets = " + ".join(r.matched_playlists)
    print(f"[{idx:>3}/{total}] {r.title[:32]:<34} | {artists_str[:18]:<20} | {str(r.detected_language):<12} | -> {targets}", flush=True)


def main():
    parser = argparse.ArgumentParser(description="YTM Auto Sorter CLI")
    parser.add_argument("--sync", action="store_true", help="Actually add songs to playlists (default is dry-run)")
    parser.add_argument("--config", default="config.json", help="Path to config JSON")
    args = parser.parse_args()

    config = AppConfig(**json.loads(Path(args.config).read_text(encoding="utf-8")))
    yt = get_ytmusic_client()
    db = CacheDB()
    classifier = TrackClassifier(yt, config, db)
    engine = SyncEngine(yt, config, classifier)

    dry_run = not args.sync
    print(f"\n{'[DRY RUN - NO CHANGES]' if dry_run else '[LIVE SYNC]'} Scanning last {config.scan_limit} liked songs...\n", flush=True)

    results = engine.run(dry_run=dry_run, on_progress=print_row)

    print(f"\nDone! Processed {len(results)} tracks.")
    if dry_run:
        print("Output verify kar le; agar sab sahi hai toh run kar: python run.py --sync")


if __name__ == "__main__":
    main()