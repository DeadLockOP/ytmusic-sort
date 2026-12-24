import time
from ytmusicapi import YTMusic

BATCH_SIZE = 50

# Paste the sorted dictionary of NEW songs here each time you sync:
NEW_TRACKS = {
    "English Love": [],
    "English Sad": [],
    "Bengali Love": [],
    "Bengali Sad": [],
    "Hindi Love & Soul": [],
    "Long Ride English": [],
    "Long Ride Hindi": [],
    "Rap & Desi Hip-Hop": [],
    "EDM, Phonk & Bass": [],
    "Party & Desi Bangers": [],
    "Rainy Day": [],
    "Nostalgia & Throwbacks": [],
    "Late Night & Dark Chill": [],
    "Acoustic, Classical & Focus": [],
}


def main():
    yt = YTMusic("browser.json")
    playlists = {
        pl["title"].strip().lower(): pl["playlistId"]
        for pl in yt.get_library_playlists(limit=100)
    }

    total_added = 0
    for name, ids in NEW_TRACKS.items():
        if not ids:
            continue

        pid = playlists.get(name.lower())
        if not pid:
            print(f"[MISSING] Playlist '{name}' not found—check its exact name.")
            continue

        # Double-check existing tracks so duplicates never slip in
        existing_tracks = yt.get_playlist(pid, limit=None).get("tracks", [])
        existing_ids = {t.get("videoId") for t in existing_tracks if t.get("videoId")}
        to_add = [vid for vid in dict.fromkeys(ids) if vid not in existing_ids]

        if not to_add:
            print(f"[SKIP] '{name}' already has all of these tracks.")
            continue

        added = 0
        for i in range(0, len(to_add), BATCH_SIZE):
            chunk = to_add[i : i + BATCH_SIZE]
            try:
                yt.add_playlist_items(pid, chunk, duplicates=False)
                added += len(chunk)
            except Exception:
                for vid in chunk:
                    try:
                        yt.add_playlist_items(pid, [vid], duplicates=False)
                        added += 1
                        time.sleep(0.3)
                    except Exception:
                        print(f"  [FAILED] {vid} in '{name}'")
            time.sleep(1.5)

        total_added += added
        print(f"[UPDATED] '{name}': +{added} new tracks")

    print(f"\nSync complete! Total new tracks added: {total_added}")


if __name__ == "__main__":
    main()