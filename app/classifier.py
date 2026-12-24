import json
import re
import subprocess
from typing import Dict, List, Optional, Tuple
import requests
from langdetect import DetectorFactory, detect
from ytmusicapi import YTMusic

from app.database import CacheDB
from app.models import AppConfig, ClassificationResult, TrackInfo

try:
    import imageio_ffmpeg
    import numpy as np
    from scipy.signal import butter, filtfilt
    from yt_dlp import YoutubeDL

    HAS_AUDIO_CHECK = True
except ImportError:
    HAS_AUDIO_CHECK = False

DetectorFactory.seed = 0

SCRIPT_RANGES = {
    "hi": re.compile(r"[\u0900-\u097F]"),
    "bn": re.compile(r"[\u0980-\u09FF]"),
    "ta": re.compile(r"[\u0B80-\u0BFF]"),
    "te": re.compile(r"[\u0C00-\u0C7F]"),
    "pa": re.compile(r"[\u0A00-\u0A7F]"),
    "ja": re.compile(r"[\u3040-\u30FF\u4E00-\u9FFF]"),
    "ko": re.compile(r"[\uAC00-\uD7AF]"),
    "ru": re.compile(r"[\u0400-\u04FF]"),
}

PHONETIC_CLUES = {
    "bn": {
        "tumi", "ami", "bhalobasha", "valobasha", "mon", "amar", "tomar",
        "ekla", "akash", "bristi", "hridoy", "kotha", "swapno", "gaan", "prem",
        "kichukkhon", "borisho", "dhora", "mane", "mana", "haatey", "mutho",
        "chotto", "duto", "shalik", "murubbi", "kalyani", "rohit", "bhalobashi",
        "tomake", "chuye", "dilam", "ekanto", "byaktigoto", "majhe", "tobo",
        "biroh", "jodi", "thake", "onuvobe", "roddur", "nutan", "juger",
        "bhore", "jiya", "tui", "chara", "sukher", "laagi", "bela", "bose",
        "moshader", "chumu", "pujabarshiki", "geet", "gobindo", "purnima",
        "sondhay", "rahite", "jhikimiki", "madhuro", "dhwani", "baje", "upo"
    },
    "hi": {
        "dil", "pyaar", "pyar", "ishq", "tera", "mera", "tum", "kya", "nahi",
        "zindagi", "mohabbat", "yaad", "khuda", "jaan", "sanam", "humsafar",
        "arz", "jhuki", "nazar", "haule", "husn", "afsos", "jhol", "maand",
        "pasoori", "kahani", "kahan", "baatein", "raat", "safar", "hoon", "mein",
        "hum", "tere", "mere", "kuch", "bhi", "agar", "kahoon", "phir", "mujhe",
        "saajna", "sajnaa", "mudde", "intezaar", "pardah", "zhaipay", "bepanah",
        "bekhabar", "awarapan", "kismat", "preet", "chaand", "lamhe", "dastaan",
        "hawayein", "waade", "yaadon", "aashiqui", "dooriyan", "shab", "banjare",
        "bheegey", "hont", "kaho", "tujhi", "baap", "jee", "lenge", "tujhe",
        "tumko", "humko", "yaha", "kaise", "kaisa", "ranjhana", "sohneya",
        "behka", "rihaayi", "fizayen", "kangana", "guzara", "fitoor", "haasil",
        "jaana", "basera", "dori", "leja", "taaj", "shrinkhal", "wajah",
        "barsaat", "gundagardi", "aahe", "paap", "kahin", "door"
    },
    "pa": {
        "patola", "kamlee", "zulfaan", "saada", "munde", "gallan", "karni",
        "kivein", "mukhade", "jind", "mahi", "majhail", "parshawan", "chal",
        "chann", "kitthan", "khushiyaan", "umraan", "lameriyan"
    },
    "ta": {
        "kaadhal", "kadhal", "uyire", "kanne", "azhage", "enna", "unna",
        "poove", "vaathi", "kuthu", "nanba", "ponnu", "anbe"
    },
}

BENGALI_ARTISTS = {
    "taalpatar shepai", "anjan dutt", "anjan dutta", "sandhya mukherjee",
    "chandrabindoo", "lagnajita chakraborty", "suchismita kanjilal",
    "hatirpool sessions", "shifat", "anirban sikdar", "anupam roy",
    "arindom", "fossils", "rupam islam", "hemanta mukherjee", "shyamal mitra"
}

HINDI_SECONDARY_PARTICLES = {
    "na", "tera", "teri", "tere", "mera", "meri", "mere", "tu", "tum",
    "ho", "hai", "se", "ko", "ka", "ki", "bhi", "aur", "par", "jo", "yeh", "woh"
}

ENGLISH_TITLE_CLUES = {
    "the", "your", "my", "you", "with", "from", "for", "girl", "boy", "car",
    "mum", "mom", "night", "world", "love", "stay", "falling", "away", "time",
    "back", "never", "gonna", "wanna", "heart", "eyes", "dream", "baby", "song",
    "character", "street", "road", "man", "woman", "day", "life", "fire",
    "dark", "darkness", "light", "music", "dance"
}

OST_TITLE_CLUES = {
    "ost", "opening", "ending", "bgm", "theme", "symphony",
    "piano", "violin", "cello", "orchestra", "instrumental", "anime",
    "shingeki", "titan", "vinland", "chainsaw", "naruto", "jujutsu", "demon",
    "akuma", "cinematic", "choso", "gojo", "sukuna", "valorant",
    "fingerstyle", "fingersty", "guitar"
}

ANIME_COMPOSERS = {
    "hiroyuki sawano", "sawanohiroyuki[nzk]", "shiro sagisu", "kensuke ushio",
    "yoko kanno", "joe hisaishi", "yuki kajiura", "kohta yamamoto", "kevin penkin",
    "radwimps", "lisa", "aimer", "yoasobi", "linked horizon", "sim", "tk from",
    "samuel kim", "hoyo-mix", "ludwig göransson", "toby fox",
    "james liam figueroa", "hiroaki tsutsumi", "yuka kitamura", "leo twins",
    "nekki games", "hurakion", "masahiro tokuda", "yangyinyue",
    "tatsuya kitani", "tuki.", "goose house", "minami", "hitsujibungaku",
    "yuki hayashi", "rosa walton", "shinsei kamattechan", "kenshi yonezu",
    "creepy nuts", "king gnu", "eve", "official hige dandism", "kana-boon",
    "spyair", "flow", "ado", "fujii kaze", "vaundy", "yorushika", "zutomayo",
    "steve memmolo", "kenneth acoustic", "jacob's piano", "ben berkenbosch",
    "yatao", "emptiness", "lesfm", "antent", "yash garg", "jack of all"
}


class TrackClassifier:
    def __init__(self, yt: YTMusic, config: AppConfig, db: CacheDB):
        self.yt = yt
        self.config = config
        self.db = db
        self.sorted_rules = sorted(config.rules, key=lambda r: r.priority)
        self._llm_available = config.use_local_llm

    def _detect_script_lang(self, text: str) -> Optional[str]:
        for lang, pattern in SCRIPT_RANGES.items():
            if pattern.search(text):
                return lang
        return None

    def _detect_phonetic_lang(self, text: str) -> Optional[str]:
        words = set(re.findall(r"[a-zA-Z]+", text.lower()))
        best_lang = None
        best_hits = 0
        for lang, vocab in PHONETIC_CLUES.items():
            hits = len(words.intersection(vocab))
            if hits > best_hits:
                best_hits = hits
                best_lang = lang
        if best_hits >= 1:
            return best_lang
        if "main" in words and words.intersection(HINDI_SECONDARY_PARTICLES):
            return "hi"
        return None

    def _fetch_ytm_lyrics(self, video_id: str) -> Optional[str]:
        try:
            watch = self.yt.get_watch_playlist(videoId=video_id)
            lyrics_id = watch.get("lyrics")
            if lyrics_id:
                lyrics_data = self.yt.get_lyrics(lyrics_id)
                text = (lyrics_data or {}).get("lyrics", "").strip()
                if len(text) > 25:
                    return text[:400]
        except Exception:
            pass
        return None

    def _fetch_description(self, video_id: str) -> str:
        try:
            song_data = self.yt.get_song(video_id)
            micro = song_data.get("microformat", {}).get("microformatDataRenderer", {})
            return micro.get("description", "") or ""
        except Exception:
            return ""

    def _is_instrumental_or_ost(self, track: TrackInfo) -> bool:
        title_lower = track.title.lower()
        artists_lower = {a.lower() for a in track.artists}
        if artists_lower.intersection(ANIME_COMPOSERS):
            return True
        words = set(re.findall(r"[a-zA-Z]+", title_lower))
        return bool(words.intersection(OST_TITLE_CLUES))

    def _query_local_llm(self, track: TrackInfo) -> Optional[str]:
        """Queries local Ollama model; returns None if uncertain so track goes to Needs Review."""
        if not self._llm_available:
            return None
        prompt = (
            f"Identify the primary vocal language of this music track.\n"
            f"Title: {track.title}\n"
            f"Artists: {', '.join(track.artists)}\n"
            f"Album: {track.album_name or 'Unknown'}\n\n"
            f"Rules:\n"
            f"1. Set 'anime_series' to the exact Japanese anime name ONLY if you are certain this is an anime OP/ED/OST. Otherwise 'none'.\n"
            f"2. Set 'confidence' to 'high' ONLY if you recognize the artist/song with certainty. Otherwise set 'confidence' to 'low'.\n"
            f'Reply ONLY in JSON: {{"lang": "hi|bn|pa|en|ja|ko|pt|es|ru|instrumental|unknown", "anime_series": "none", "confidence": "high|low"}}'
        )
        try:
            resp = requests.post(
                "http://localhost:11434/api/generate",
                json={
                    "model": self.config.llm_model,
                    "prompt": prompt,
                    "format": "json",
                    "stream": False,
                    "options": {"temperature": 0.0, "num_predict": 70},
                },
                timeout=10,
            )
            if resp.status_code == 200:
                data = json.loads(resp.json().get("response", "{}"))
                lang = str(data.get("lang", "")).strip().lower()
                anime_name = str(data.get("anime_series", "none")).strip().lower()
                conf_level = str(data.get("confidence", "low")).strip().lower()

                invalid_anime = {"", "none", "unknown", "n/a", "null", "false", "no", "not applicable"}
                if anime_name not in invalid_anime and len(anime_name) > 2 and lang not in {"hi", "bn", "pa", "pt"}:
                    return "anime"
                if conf_level != "high":
                    return None
                if lang and lang != "unknown":
                    return "hi" if lang == "ur" else lang
        except requests.exceptions.ConnectionError:
            self._llm_available = False
        except Exception:
            pass
        return None

    def _window_has_vocals(self, ffmpeg_exe: str, stream_url: str, start_sec: int, clip_len: int) -> Optional[bool]:
        cmd = [
            ffmpeg_exe,
            "-ss", str(start_sec),
            "-t", str(clip_len),
            "-i", stream_url,
            "-f", "s16le",
            "-ac", "1",
            "-ar", "16000",
            "-loglevel", "quiet",
            "pipe:1",
        ]
        raw_audio = subprocess.check_output(cmd, timeout=12)
        samples = np.frombuffer(raw_audio, dtype=np.int16).astype(np.float32) / 32768.0
        if len(samples) < 16000 * 4:
            return None

        sr = 16000
        b, a = butter(4, [300 / (sr / 2), 3000 / (sr / 2)], btype="band")
        vocal_band = filtfilt(b, a, samples)

        frame_len = int(sr * 0.05)
        n_frames = len(vocal_band) // frame_len
        frames = vocal_band[: n_frames * frame_len].reshape(n_frames, frame_len)

        envelope = np.sqrt(np.mean(frames**2, axis=1)) + 1e-8
        env_norm = (envelope - np.mean(envelope)) / (np.std(envelope) + 1e-8)
        fft_env = np.abs(np.fft.rfft(env_norm))
        freqs = np.fft.rfftfreq(len(env_norm), d=0.05)
        syllabic_mod = float(
            np.mean(fft_env[(freqs >= 3.0) & (freqs <= 8.0)])
            / (np.mean(fft_env[(freqs >= 0.5) & (freqs <= 10.0)]) + 1e-8)
        )

        zcr = np.mean(np.abs(np.diff(np.sign(frames), axis=1)) > 0, axis=1)
        zcr_std = float(np.std(zcr))

        return bool(syllabic_mod >= 1.12 or zcr_std >= 0.045)

    def _analyze_audio_vocals(self, track: TrackInfo) -> Optional[str]:
        if not HAS_AUDIO_CHECK:
            return None
        try:
            ydl_opts = {"format": "bestaudio/best", "quiet": True, "no_warnings": True}
            with YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(f"https://www.youtube.com/watch?v={track.video_id}", download=False)
                stream_url = info.get("url") or (info.get("requested_formats") or [{}])[0].get("url")
            if not stream_url:
                return None

            dur = track.duration_sec or 150
            windows = [(max(5, int(dur * 0.25)), 12), (max(20, int(dur * 0.60)), 12)]
            ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()

            checked = 0
            for start_s, len_s in windows:
                has_v = self._window_has_vocals(ffmpeg_exe, stream_url, start_s, len_s)
                if has_v is None:
                    continue
                checked += 1
                if has_v:
                    return "vocal_no_lyrics"

            return "instrumental" if checked >= 1 else None
        except Exception:
            return None

    def detect_language_and_signals(self, track: TrackInfo) -> Tuple[Optional[str], int, str, str]:
        cached = self.db.get_track(track.video_id)
        if cached and cached["detected_language"]:
            return (
                cached["detected_language"],
                cached["confidence"],
                f"cache:{cached['signal_source']}",
                cached["record_label"] or "",
            )

        # Fast Path 1: Unicode Script
        script_lang = self._detect_script_lang(f"{track.title} {' '.join(track.artists)}")
        if script_lang:
            self.db.save_track(track.video_id, track.title, track.artists, script_lang, 60, "script")
            return script_lang, 60, "script", ""

        # Fast Path 2: Known Bengali Artist
        artists_lower = {a.lower() for a in track.artists}
        if artists_lower.intersection(BENGALI_ARTISTS):
            self.db.save_track(track.video_id, track.title, track.artists, "bn", 55, "bengali_artist")
            return "bn", 55, "bengali_artist", ""

        # Fast Path 3: Explicit OST / Instrumental / Fingerstyle in Title or Composer
        if self._is_instrumental_or_ost(track):
            self.db.save_track(track.video_id, track.title, track.artists, "instrumental", 50, "ost_title")
            return "instrumental", 50, "ost_title", ""

        # Fast Path 4: Unambiguous Romanized Indian words in Title
        phonetic_title = self._detect_phonetic_lang(track.title)
        if phonetic_title:
            self.db.save_track(track.video_id, track.title, track.artists, phonetic_title, 45, "phonetic_title")
            return phonetic_title, 45, "phonetic_title", ""

        scores: Dict[str, int] = {}
        sources: List[str] = []

        def add_score(lang: Optional[str], pts: int, src: str):
            if not lang:
                return
            norm = "hi" if lang == "ur" else lang
            scores[norm] = scores.get(norm, 0) + pts
            sources.append(f"{src}:{norm}(+{pts})")

        # Lyrics check
        lyrics_text = self._fetch_ytm_lyrics(track.video_id)
        if lyrics_text:
            lyric_script = self._detect_script_lang(lyrics_text)
            if lyric_script:
                add_score(lyric_script, 55, "ytm_lyrics")
            else:
                phonetic_in_lyrics = self._detect_phonetic_lang(lyrics_text)
                if phonetic_in_lyrics:
                    add_score(phonetic_in_lyrics, 50, "ytm_lyrics_phonetic")
                else:
                    try:
                        det = detect(lyrics_text)
                        if det not in {"id", "ms", "so"}:
                            add_score(det, 45, "ytm_lyrics")
                    except Exception:
                        pass

        desc = ""
        if not scores:
            desc = self._fetch_description(track.video_id)
            desc_lower = desc.lower()
            for lang_code, markers in {
                "hi": ["language: hindi", "#hindi", "hindi song", "bollywood", "urdu", "coke studio"],
                "bn": ["language: bengali", "#bengali", "bengali song", "bangla", "anupam roy", "svf"],
                "ta": ["language: tamil", "#tamil", "tamil song", "kollywood"],
                "pa": ["language: punjabi", "#punjabi", "punjabi song"],
                "ja": ["anime", "japanese", "shingeki", "vinland", "chainsaw man"],
            }.items():
                if any(m in desc_lower for m in markers):
                    add_score(lang_code, 40, "description")

        # High-confidence Local LLM Brain
        if not scores:
            llm_tag = self._query_local_llm(track)
            if llm_tag:
                add_score(llm_tag, 48, "ollama_llm")

        # Weak title clue kept below confidence threshold (25 < 40) so unsure tracks go to Needs Review
        if not scores:
            title_words = set(re.findall(r"[a-zA-Z]+", track.title.lower()))
            if len(title_words.intersection(ENGLISH_TITLE_CLUES)) >= 2:
                add_score("en", 25, "en_title_weak")

        # Audio Vocal DSP Check as final fallback
        if not scores:
            audio_tag = self._analyze_audio_vocals(track)
            if audio_tag:
                add_score(audio_tag, 45, "audio_dsp")

        best_lang: Optional[str] = None
        best_score = 0
        if scores:
            best_lang, best_score = max(scores.items(), key=lambda x: x[1])

        source_summary = ", ".join(sources) if sources else "none"
        self.db.save_track(
            video_id=track.video_id,
            title=track.title,
            artists=track.artists,
            detected_language=best_lang,
            confidence=best_score,
            signal_source=source_summary,
            record_label=desc[:150],
        )
        return best_lang, best_score, source_summary, desc

    def classify(self, track: TrackInfo) -> ClassificationResult:
        lang, conf, source_summary, desc = self.detect_language_and_signals(track)
        matched: List[str] = []

        clean_text = f"{track.title} {' '.join(track.artists)}".lower()
        artists_lower = {a.lower() for a in track.artists}

        for rule in self.sorted_rules:
            m = rule.match
            if m.exclude_artists and any(ex.lower() in artists_lower for ex in m.exclude_artists):
                continue
            if m.exclude_languages and lang and lang.lower() in {l.lower() for l in m.exclude_languages}:
                continue

            checks: List[bool] = []
            if m.types:
                checks.append(track.track_type.lower() in {t.lower() for t in m.types})
            if m.min_duration_sec:
                checks.append(track.duration_sec >= m.min_duration_sec)
            if m.artists:
                checks.append(
                    any(
                        a.lower() in artists_lower
                        or bool(re.search(rf"\b{re.escape(a.lower())}\b", track.title.lower()))
                        for a in m.artists
                    )
                )
            if m.keywords:
                checks.append(any(re.search(rf"\b{re.escape(kw.lower())}\b", clean_text) for kw in m.keywords))
            if m.labels:
                checks.append(any(lbl.lower() in desc.lower() for lbl in m.labels))
            if m.languages:
                checks.append(bool(lang and lang.lower() in {l.lower() for l in m.languages}))

            hit = (all(checks) if m.all_must_match else any(checks)) if checks else False

            if not hit and m.fallback and lang == "en" and conf >= 40:
                hit = True

            if hit:
                matched.append(rule.name)
                if rule.stop_after_match:
                    break

        if not matched:
            matched.append(self.config.unsorted_playlist_name)

        return ClassificationResult(
            video_id=track.video_id,
            title=track.title,
            artists=track.artists,
            detected_language=lang,
            language_confidence=conf,
            signal_source=source_summary,
            matched_playlists=matched,
        )