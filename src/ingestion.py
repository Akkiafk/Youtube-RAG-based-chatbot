from youtube_transcript_api import (
    YouTubeTranscriptApi,
    TranscriptsDisabled,
    NoTranscriptFound,
    VideoUnavailable,
    RequestBlocked,
    IpBlocked
)

from transformers import AutoTokenizer
from langchain_core.documents import Document

from src.config import (
    EMBEDDING_MODEL,
    CHUNK_SIZE,
    CHUNK_OVERLAP
)

tokenizer = AutoTokenizer.from_pretrained(EMBEDDING_MODEL)


def fetch_transcript(video_id, languages=None):

    if languages is None:
        languages = ["en"]

    try:
        ytt_api = YouTubeTranscriptApi()
        return ytt_api.fetch(video_id, languages=languages)

    except TranscriptsDisabled:
        raise RuntimeError("Transcripts are disabled.")

    except NoTranscriptFound:
        raise RuntimeError("No transcript in requested languages.")

    except VideoUnavailable:
        raise RuntimeError("Video is unavailable.")

    except (RequestBlocked, IpBlocked):
        raise RuntimeError("YouTube blocked the request.")


def create_chunks(
    transcript_list,
    video_id,
    chunk_size=CHUNK_SIZE,
    chunk_overlap=CHUNK_OVERLAP
):

    chunks = []
    current = []

    def count_tokens(snippets):
        text = " ".join(s.text for s in snippets)
        return len(tokenizer.encode(text))

    def save_chunk(snippets):
        return Document(
            page_content=" ".join(s.text for s in snippets),
            metadata={
                "video_id": video_id,
                "start": snippets[0].start,
                "end": max(
                    s.start + s.duration for s in snippets
                )
            }
        )

    for snippet in transcript_list:

        if count_tokens([snippet]) > chunk_size:
            raise ValueError(
                "Individual snippet exceeds token limit"
            )

        if current and count_tokens(current + [snippet]) > chunk_size:

            chunks.append(save_chunk(current))

            overlap = []

            for s in reversed(current):
                if count_tokens([s] + overlap) > chunk_overlap:
                    break

                overlap.insert(0, s)

            current = overlap

            while current and count_tokens(current + [snippet]) > chunk_size:
                current.pop(0)

        current.append(snippet)

    if current:
        chunks.append(save_chunk(current))

    return chunks