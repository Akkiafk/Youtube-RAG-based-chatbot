from pathlib import Path
import json
from youtube_transcript_api import (
    FetchedTranscript,
    FetchedTranscriptSnippet
)
import hashlib
import re

from src.config import EMBEDDING_MODEL
from src import config

from langchain_community.vectorstores import FAISS


CACHE_DIR = Path(__file__).resolve().parent.parent / "cache"

CACHE_DIR.mkdir(parents=True, exist_ok=True)

def get_cache_signature():
    settings = {
        "embedding_model": EMBEDDING_MODEL,
        "chunk_size": config.CHUNK_SIZE,
        "chunk_overlap": config.CHUNK_OVERLAP,
        "cache_version": 1
    }

    settings_string = json.dumps(settings, sort_keys=True)

    return hashlib.sha256(
        settings_string.encode()
    ).hexdigest()[:16]

def get_cache_path(video_id):
    if not re.fullmatch(r"[A-Za-z0-9_-]{11}", video_id):
        raise ValueError("Invalid YouTube video ID")

    signature = get_cache_signature()

    return CACHE_DIR / video_id / signature

def cache_exists(video_id):
    cache_path = get_cache_path(video_id)

    return (
        (cache_path / "transcript.json").is_file()
        and (cache_path / "faiss" / "index.faiss").is_file()
        and (cache_path / "faiss" / "index.pkl").is_file()
    )

def save_cache(video_id, transcript, vector_store):
    cache_path = get_cache_path(video_id)
    cache_path.mkdir(parents=True, exist_ok=True)

    transcript_data = {
        "snippets": transcript.to_raw_data(),
        "video_id": transcript.video_id,
        "language": transcript.language,
        "language_code": transcript.language_code,
        "is_generated": transcript.is_generated
    }

    with open(cache_path / "transcript.json", "w", encoding="utf-8") as f:
        json.dump(transcript_data, f, ensure_ascii=False)

    vector_store.save_local(str(cache_path / "faiss"))


def load_cache(video_id, embeddings):
    cache_path = get_cache_path(video_id)

    with open(cache_path / "transcript.json", "r", encoding="utf-8") as f:
        data = json.load(f)

    transcript = FetchedTranscript(
        snippets=[
            FetchedTranscriptSnippet(**snippet)
            for snippet in data["snippets"]
        ],
        video_id=data["video_id"],
        language=data["language"],
        language_code=data["language_code"],
        is_generated=data["is_generated"]
    )

    vector_store = FAISS.load_local(
        str(cache_path / "faiss"),
        embeddings,
        allow_dangerous_deserialization=True
    )

    return transcript, vector_store