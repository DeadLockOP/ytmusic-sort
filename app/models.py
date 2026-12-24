from typing import List, Optional
from pydantic import BaseModel, Field


class RuleCriteria(BaseModel):
    types: List[str] = Field(default_factory=list)
    min_duration_sec: Optional[int] = None
    artists: List[str] = Field(default_factory=list)
    exclude_artists: List[str] = Field(default_factory=list)
    languages: List[str] = Field(default_factory=list)
    exclude_languages: List[str] = Field(default_factory=list)
    labels: List[str] = Field(default_factory=list)
    keywords: List[str] = Field(default_factory=list)
    all_must_match: bool = False
    fallback: bool = False


class PlaylistRule(BaseModel):
    name: str
    priority: int = 10
    stop_after_match: bool = True
    match: RuleCriteria


class AppConfig(BaseModel):
    scan_limit: int = 300
    use_local_llm: bool = True
    llm_model: str = "qwen2.5:3b"
    unsorted_playlist_name: str = "YTM Sorter - Needs Review"
    rules: List[PlaylistRule]


class TrackInfo(BaseModel):
    video_id: str
    title: str
    artists: List[str] = Field(default_factory=list)
    album_name: Optional[str] = None
    duration_sec: int = 0
    track_type: str = "song"


class ClassificationResult(BaseModel):
    video_id: str
    title: str
    artists: List[str]
    detected_language: Optional[str] = None
    language_confidence: int = 0
    signal_source: str = "none"
    matched_playlists: List[str] = Field(default_factory=list)