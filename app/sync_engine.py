from typing import Callable, Dict, List, Optional, Set
from ytmusicapi import YTMusic

from app.classifier import TrackClassifier
from app.models import AppConfig, ClassificationResult, TrackInfo


class SyncEngine:
    def __init__(self, yt: YTMusic, config: AppConfig, classifier: TrackClassifier):
        self.yt = yt
        self.config = config
        self.classifier = classifier
        self._playlist_id_cache: Dict[str, str] = {}
        self._playlist_tracks_cache: Dict[str, Set[str]] = {}

    def _load_existing_playlists(self) -> None:
        playlists = self.yt.get_library_playlists(limit=100)
        for pl in playlists:
            title = pl.get("title", "").strip()
            pid = pl.get("playlistId")
            if title and pid:
                self._playlist_id_cache[title.lower()] = pid

    def get_or_create_playlist(self, name: str, dry_run: bool = True) -> str:
        key = name.strip().lower()
        if key in self._playlist_id_cache:
            return self._playlist_id_cache[key]
        if dry_run:
            return f"DRY_RUN_NEW::{name}"
        new_id = self.yt.create_playlist(title=name, description="Auto-managed by YTM-AutoSorter")
        self._playlist_id_cache[key] = new_id
        self._playlist_tracks_cache[new_id] = set()
        return new_id

    def _get_existing_video_ids(self, playlist_id: str) -> Set[str]:
        if playlist_id.startswith("DRY_RUN_NEW::"):
            return set()
        if playlist_id in self._playlist_tracks_cache:
            return self._playlist_tracks_cache[playlist_id]
        pl_data = self.yt.get_playlist(playlist_id, limit=1000)
        vids = {t["videoId"] for t in pl_data.get("tracks", []) if t.get("videoId")}
        self._playlist_tracks_cache[playlist_id] = vids
        return vids

    def fetch_liked_tracks(self) -> List[TrackInfo]:
        liked = self.yt.get_liked_songs(limit=self.config.scan_limit)
        tracks: List[TrackInfo] = []
        for item in liked.get("tracks", []):
            vid = item.get("videoId")
            if not vid:
                continue
            artists = [a["name"] for a in item.get("artists", []) if a.get("name")]
            album = item.get("album") or {}
            tracks.append(
                TrackInfo(
                    video_id=vid,
                    title=item.get("title", "Unknown"),
                    artists=artists,
                    album_name=album.get("name"),
                    duration_sec=item.get("duration_seconds") or 0,
                    track_type=item.get("resultType") or "song",
                )
            )
        return tracks

    def run(
        self,
        dry_run: bool = True,
        on_progress: Optional[Callable[[int, int, ClassificationResult], None]] = None,
    ) -> List[ClassificationResult]:
        self._load_existing_playlists()
        liked_tracks = self.fetch_liked_tracks()
        total = len(liked_tracks)
        results: List[ClassificationResult] = []
        pending_adds: Dict[str, List[str]] = {}

        for idx, track in enumerate(liked_tracks, start=1):
            res = self.classifier.classify(track)
            results.append(res)
            if on_progress:
                on_progress(idx, total, res)

            if not dry_run:
                for target_name in res.matched_playlists:
                    pid = self.get_or_create_playlist(target_name, dry_run=False)
                    existing_vids = self._get_existing_video_ids(pid)
                    if track.video_id not in existing_vids:
                        pending_adds.setdefault(pid, []).append(track.video_id)
                        existing_vids.add(track.video_id)

        if not dry_run:
            for pid, video_ids in pending_adds.items():
                if video_ids:
                    self.yt.add_playlist_items(pid, video_ids, duplicates=False)

        return results