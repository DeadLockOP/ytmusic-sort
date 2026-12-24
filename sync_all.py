import re
import time
from ytmusicapi import YTMusic

PRIVACY_STATUS = "PRIVATE"
BATCH_SIZE = 50

MOOD_PLAYLISTS = [
    "English Love",
    "English Sad",
    "Bengali Love",
    "Bengali Sad",
    "Hindi Love & Soul",
    "Long Ride English",
    "Long Ride Hindi",
    "Rap & Desi Hip-Hop",
    "EDM, Phonk & Bass",
    "Party & Desi Bangers",
    "Rainy Day",
    "Nostalgia & Throwbacks",
    "Late Night & Dark Chill",
    "Acoustic, Classical & Focus",
]

DIRECT_MASTER_MAP = {
    "english love": "English General",
    "english sad": "English General",
    "long ride english": "English General",
    "hindi love & soul": "Hindi General",
    "long ride hindi": "Hindi General",
    "bengali love": "Bengali General",
    "bengali sad": "Bengali General",
    "rap & desi hip-hop": "Desi Rap General",
}

MIXED_MOOD_PLAYLISTS = {
    "edm, phonk & bass",
    "party & desi bangers",
    "rainy day",
    "nostalgia & throwbacks",
    "late night & dark chill",
    "acoustic, classical & focus",
}

DESI_RAP_HINTS = {
    "seedhe maut", "encore abj", "calm", "dl91", "kr$na", "krsna", "raftaar",
    "divine", "emiway", "mc stan", "badshah", "yo yo honey singh", "honey singh",
    "ikka", "muhfaad", "bella", "paradox", "mc square", "panther", "dino james",
    "king", "brodha v", "naezy", "prabh deep", "yashraj", "faris shafi",
    "talha anjum", "talhah yunus", "young stunners", "jokhay", "umair",
    "bohemia", "sikander kahlon", "sidhu moose wala", "sidhu moosewala",
    "karan aujla", "shubh", "ap dhillon", "gurinder gill", "diljit dosanjh",
    "parmish verma", "gippy grewal", "jass manak", "guru randhawa",
    "hardy sandhu", "harrdy sandhu", "ammy virk", "sharry maan",
    "mankirt aulakh", "nimrat khaira", "garry sandhu", "prem dhillon",
    "navaan sandhu", "cheema y", "arjjan dhillon", "arjan dhillon",
    "dhanda nyoliwala", "masoom sharma", "gulzaar chhaniwala", "kp kundu",
    "sumit goswami", "renuka panwar", "raju punjabi", "haryanvi", "punjabi",
    "freestyle", "cypher", "drill", "hip hop", "hip-hop",
}

BENGALI_HINTS = {
    # Pure Bengali bands & artists (rarely/never sing Hindi)
    "fossils", "rupam islam", "nachiketa", "anjan dutt", "kabir suman",
    "chandrabindoo", "bhoomi", "cactus", "lakkhichhara", "mohiner ghoraguli",
    "artcell", "warphase", "shironamhin", "nagar baul", "tahsan", "minar",
    "rabindra", "rabindranath", "tagore", "nazrul", "bengali", "bangla",
    # Distinct Bengali words (4+ letters / multi-word phrases, avoids false positives)
    "ami", "tumi", "tomar", "amar", "amader", "tomader", "toder",
    "bhalobasha", "bhalobashi", "bhalo", "kotha", "brishti", "bondhu",
    "mon majhi", "moner", "mone", "boba tunnel", "amake", "toke", "tomake",
    "preme", "ekla", "purano", "swapno", "nodi", "pakhi", "kemon", "keno",
    "kobe", "kothay", "chilo", "hobe", "holo", "jodi",
    "tobe", "kintu", "ki kore", "bhitoro", "bahire", "chokhe",
    "chokher", "buker", "shudhu", "ekhon", "tokhon", "kache", "dure",
    "ashbe", "jabe", "bolbo", "shono", "dekhbo", "thakbo", "valobashi",
}

HINDI_HINTS = {
    "anuv jain", "prateek kuhad", "ritviz", "atif aslam", "kk",
    "mohit chauhan", "sonu nigam", "udit narayan", "alka yagnik",
    "sunidhi chauhan", "jubin nautiyal", "darshan raval", "vishal mishra",
    "sachin-jigar", "pritam", "a.r. rahman", "ar rahman", "amit trivedi",
    "mithoon", "shankar-ehsaan-loy", "nusrat fateh", "rahat fateh",
    "b praak", "jaani", "neha kakkar", "arman malik", "amaal mallik",
    "sachet", "parampara", "jasleen royal", "rekha bhardwaj", "sukhwinder",
    "shaan", "javed ali", "sanam", "local train", "aditya rikhari",
    "mitraz", "vishal-shekhar", "salim-sulaiman", "himesh reshammiya",
    "lucky ali", "kailash kher", "ishq", "pyaar", "pyar", "dil", "tera",
    "teri", "mera", "meri", "tum", "hum", "kaise", "kyun", "zindagi",
    "raat", "chand", "khwab", "safar", "yaad", "mohabbat", "baarish",
    "mausam", "sajna", "mahi", "naina", "haule", "ka", "ki", "ke", "hai", "mein",
}

SAD_KEYWORDS = {
    "sad", "broken", "heartbreak", "tears", "cry", "alone", "lonely",
    "hurt", "pain", "miss you", "goodbye", "farewell", "judai", "tanha",
    "bewafa", "dard", "gham", "aansu", "alvida", "adhoore", "adhura",
    "toota", "bichhad", "biraho", "ekla", "dukho", "kanna", "mon kharap",
}

RIDE_KEYWORDS = {
    "ride", "highway", "road", "drive", "safar", "raaste", "manzil",
    "musafir", "caravan", "wander", "midnight", "cruise", "chale",
}

PARTY_KEYWORDS = {
    "party", "dance", "club", "dj", "remix", "bhangra", "patola",
    "nach", "nachde", "thumka", "floor", "shots", "peg", "daaru",
}

EDM_KEYWORDS = {
    "phonk", "montagem", "brazilian", "bass", "edm", "dubstep",
    "hardstyle", "techno", "house", "synthwave", "darkwave",
}

CLASSICAL_FOCUS_KEYWORDS = {
    "instrumental", "symphony", "sonata", "nocturne", "cello", "violin",
    "piano", "acoustic", "unplugged", "classical", "lofi", "lo-fi", "study",
}


def classify_language(track: dict) -> str:
    title = track.get("title", "")
    artists = " ".join(a.get("name", "") for a in track.get("artists", []))
    album = (track.get("album") or {}).get("name", "")
    blob = f"{title} {artists} {album}"
    low = blob.lower()
    words = set(re.findall(r"[a-z0-9$]+", low))

    for kw in DESI_RAP_HINTS:
        if (" " in kw and kw in low) or kw in words:
            return "Desi Rap"

    if re.search(r"[\u0A00-\u0A7F]", blob):
        return "Desi Rap"
    if re.search(r"[\u0980-\u09FF]", blob):
        return "Bengali"
    if re.search(r"[\u0900-\u097F]", blob):
        return "Hindi"

    # Check Hindi hints BEFORE Bengali hints so Hindi songs don't leak into Bengali
    for kw in HINDI_HINTS:
        if (" " in kw and kw in low) or kw in words:
            return "Hindi"

    for kw in BENGALI_HINTS:
        if (" " in kw and kw in low) or kw in words:
            return "Bengali"

    if any(w in low for w in EDM_KEYWORDS | CLASSICAL_FOCUS_KEYWORDS):
        return "Instrumental/Other"

    return "English"


def classify_mood_playlist(track: dict, lang: str) -> str:
    title = track.get("title", "")
    artists = " ".join(a.get("name", "") for a in track.get("artists", []))
    low = f"{title} {artists}".lower()
    words = set(re.findall(r"[a-z0-9]+", low))

    if lang == "Desi Rap":
        return "Rap & Desi Hip-Hop"
    if any(w in low for w in EDM_KEYWORDS):
        return "EDM, Phonk & Bass"
    if any(w in low for w in CLASSICAL_FOCUS_KEYWORDS):
        return "Acoustic, Classical & Focus"
    if (words & PARTY_KEYWORDS) or any(w in low for w in PARTY_KEYWORDS):
        return "Party & Desi Bangers"

    is_sad = bool(words & SAD_KEYWORDS) or any(w in low for w in SAD_KEYWORDS)
    is_ride = bool(words & RIDE_KEYWORDS) or any(w in low for w in RIDE_KEYWORDS)

    if lang == "Bengali":
        return "Bengali Sad" if is_sad else "Bengali Love"
    if lang == "Hindi":
        if is_ride:
            return "Long Ride Hindi"
        return "Hindi Love & Soul"
    # English default
    if is_sad:
        return "English Sad"
    if is_ride:
        return "Long Ride English"
    return "English Love"


def add_tracks_safely(yt: YTMusic, playlist_id: str, video_ids: list[str]) -> int:
    unique_ids = list(dict.fromkeys(video_ids))
    added = 0
    for i in range(0, len(unique_ids), BATCH_SIZE):
        chunk = unique_ids[i : i + BATCH_SIZE]
        try:
            yt.add_playlist_items(playlist_id, chunk, duplicates=False)
            added += len(chunk)
        except Exception:
            for vid in chunk:
                try:
                    yt.add_playlist_items(playlist_id, [vid], duplicates=False)
                    added += 1
                    time.sleep(0.3)
                except Exception:
                    pass
        time.sleep(1.5)
    return added


def main():
    yt = YTMusic("browser.json")

    print("Step 1/3: Scanning your 14 mood playlists...")
    existing_pls = {}
    already_sorted = set()
    mood_keys = {m.lower() for m in MOOD_PLAYLISTS}

    for pl in yt.get_library_playlists(limit=100):
        key = pl["title"].strip().lower()
        existing_pls[key] = pl["playlistId"]
        if key in mood_keys:
            for t in yt.get_playlist(pl["playlistId"], limit=None).get("tracks", []):
                if t.get("videoId"):
                    already_sorted.add(t["videoId"])

    print(f"  -> {len(already_sorted)} tracks already in mood playlists.")

    print("\nStep 2/3: Checking Liked Music for new unsorted tracks...")
    liked_tracks = yt.get_liked_songs(limit=None).get("tracks", [])
    new_by_mood = {m: [] for m in MOOD_PLAYLISTS}
    new_count = 0

    for t in liked_tracks:
        vid = t.get("videoId")
        if not vid or vid in already_sorted:
            continue
        already_sorted.add(vid)
        lang = classify_language(t)
        target_mood = classify_mood_playlist(t, lang)
        new_by_mood[target_mood].append(vid)
        new_count += 1
        title = t.get("title", "Unknown")
        artists = ", ".join(a.get("name", "") for a in t.get("artists", []))
        print(f"  + [{target_mood}] {title} — {artists}")

    if new_count == 0:
        print("  -> No new unsorted liked songs found.")
    else:
        for mood_name, vids in new_by_mood.items():
            if not vids:
                continue
            pid = existing_pls.get(mood_name.lower())
            if not pid:
                pid = yt.create_playlist(
                    title=mood_name,
                    description=f"Sorted Liked Music — {mood_name}",
                    privacy_status=PRIVACY_STATUS,
                )
                existing_pls[mood_name.lower()] = pid
            added = add_tracks_safely(yt, pid, vids)
            print(f"  -> Added {added} new tracks to '{mood_name}'")

    print("\nStep 3/3: Syncing 4 Master playlists (clean Hindi, no Rap in Hindi)...")
    buckets = {
        "English General": [],
        "Hindi General": [],
        "Bengali General": [],
        "Desi Rap General": [],
    }
    seen = {k: set() for k in buckets}
    rap_ids = set()
    skipped_explicit = 0

    def add_master(track: dict, bucket: str):
        nonlocal skipped_explicit
        vid = track.get("videoId")
        if not vid:
            return
        if bucket == "Desi Rap General":
            rap_ids.add(vid)
        elif bucket == "Hindi General" and vid in rap_ids:
            return
        if bucket == "Hindi General" and track.get("isExplicit"):
            skipped_explicit += 1
            return
        if vid not in seen[bucket]:
            seen[bucket].add(vid)
            buckets[bucket].append(vid)

    all_pls = yt.get_library_playlists(limit=100)
    for pl in all_pls:
        key = pl["title"].strip().lower()
        existing_pls[key] = pl["playlistId"]
        if key == "rap & desi hip-hop":
            for t in yt.get_playlist(pl["playlistId"], limit=None).get("tracks", []):
                add_master(t, "Desi Rap General")

    for pl in all_pls:
        key = pl["title"].strip().lower()
        if key == "rap & desi hip-hop":
            continue
        if key in DIRECT_MASTER_MAP:
            target = DIRECT_MASTER_MAP[key]
            for t in yt.get_playlist(pl["playlistId"], limit=None).get("tracks", []):
                if target == "Hindi General" and classify_language(t) == "Desi Rap":
                    add_master(t, "Desi Rap General")
                else:
                    add_master(t, target)
        elif key in MIXED_MOOD_PLAYLISTS:
            for t in yt.get_playlist(pl["playlistId"], limit=None).get("tracks", []):
                lang = classify_language(t)
                if lang == "Desi Rap":
                    add_master(t, "Desi Rap General")
                elif lang == "Bengali":
                    add_master(t, "Bengali General")
                elif lang == "Hindi":
                    add_master(t, "Hindi General")
                elif lang == "English":
                    add_master(t, "English General")

    buckets["Hindi General"] = [v for v in buckets["Hindi General"] if v not in rap_ids]

    for master_name, ids in buckets.items():
        if master_name.lower() in existing_pls:
            pid = existing_pls[master_name.lower()]
            cur = yt.get_playlist(pid, limit=None).get("tracks", [])
            cur_ids = {t.get("videoId") for t in cur if t.get("videoId")}
            to_add = [v for v in ids if v not in cur_ids]
        else:
            pid = yt.create_playlist(
                title=master_name,
                description=f"Master playlist — {master_name}",
                privacy_status=PRIVACY_STATUS,
            )
            to_add = ids

        if to_add:
            added = add_tracks_safely(yt, pid, to_add)
            print(f"  -> '{master_name}': +{added} tracks added")
        else:
            print(f"  -> '{master_name}': already up to date")

    print(f"\nAll done! (Skipped {skipped_explicit} Hindi Explicit [E] tracks)")


if __name__ == "__main__":
    main()