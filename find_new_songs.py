from ytmusicapi import YTMusic

TARGET_PLAYLISTS = {
    "english love",
    "english sad",
    "bengali love",
    "bengali sad",
    "hindi love & soul",
    "long ride english",
    "long ride hindi",
    "rap & desi hip-hop",
    "edm, phonk & bass",
    "party & desi bangers",
    "rainy day",
    "nostalgia & throwbacks",
    "late night & dark chill",
    "acoustic, classical & focus",
}


def main():
    yt = YTMusic("browser.json")

    print("Scanning your 14 sorted playlists...")
    already_sorted = set()
    for pl in yt.get_library_playlists(limit=100):
        title_key = pl["title"].strip().lower()
        if title_key in TARGET_PLAYLISTS:
            details = yt.get_playlist(pl["playlistId"], limit=None)
            for track in details.get("tracks", []):
                if track.get("videoId"):
                    already_sorted.add(track["videoId"])

    print(f"Found {len(already_sorted)} tracks already sorted across your playlists.")

    print("Fetching your Liked Music...")
    liked = yt.get_liked_songs(limit=None)
    new_lines = []
    seen_new = set()

    for track in liked.get("tracks", []):
        vid = track.get("videoId")
        if not vid or vid in already_sorted or vid in seen_new:
            continue
        seen_new.add(vid)
        title = track.get("title", "Unknown").strip()
        artists = ", ".join(a["name"] for a in track.get("artists", [])) or "Unknown"
        new_lines.append(f"{title} — {artists} [{vid}]")

    if not new_lines:
        print("\nYou're all caught up! No new unsorted songs found.")
        return

    with open("new_songs.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(new_lines))

    print(f"\nFound {len(new_lines)} new unsorted songs! Saved to new_songs.txt:")
    print("-" * 50)
    for line in new_lines:
        print(line)


if __name__ == "__main__":
    main()