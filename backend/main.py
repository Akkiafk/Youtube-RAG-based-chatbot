import os
from fastapi import FastAPI, HTTPException
from uuid import uuid4
from urllib.parse import urlparse, parse_qs
import re
import logging
from fastapi.middleware.cors import CORSMiddleware

from backend.schemas import (
    VideoRequest,
    VideoResponse,
    ChatRequest,
    ChatResponse,
    SummaryRequest,
    SummaryResponse,
    ClearHistoryRequest
)

from src.ingestion import fetch_transcript, create_chunks
from src.embeddings import load_embeddings, create_vector_store
from src.retrieval import load_reranker, create_reranked_retriever
from src.rag import load_llm, create_rag_chain
from src.conversation import ConversationalRAG
from src.summarization import summarize_video
from src.cache import cache_exists, save_cache, load_cache


logger = logging.getLogger(__name__)

app = FastAPI(title="YouTube RAG Chatbot")
allowed_origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173"
]

frontend_url = os.getenv("FRONTEND_URL")

if frontend_url:
    allowed_origins.append(frontend_url.rstrip("/"))

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)
sessions = {}

embeddings = load_embeddings()
reranker = load_reranker()
llm = load_llm()


@app.get("/health")
def health_check():
    return {"status": "ok"}


def extract_video_id(url):
    parsed = urlparse(url.strip())
    host = parsed.hostname

    if host == "youtu.be":
        video_id = parsed.path.strip("/")

    elif host in ("youtube.com", "www.youtube.com", "m.youtube.com"):
        if parsed.path == "/watch":
            video_id = parse_qs(parsed.query).get("v", [""])[0]
        elif parsed.path.startswith("/shorts/"):
            video_id = parsed.path.split("/")[2]
        else:
            video_id = ""
    else:
        video_id = ""

    if not re.fullmatch(r"[a-zA-Z0-9_-]{11}", video_id):
        raise ValueError("Invalid YouTube URL")

    return video_id


@app.post("/ingest", response_model=VideoResponse)
def ingest_video(request: VideoRequest):

    try:
        video_id = extract_video_id(request.url)

    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Invalid YouTube URL"
        )

    try:
        transcript = None
        vector_store = None

        # Check for existing cache
        if cache_exists(video_id):

            try:
                print(f"Cache HIT: {video_id}")

                transcript, vector_store = load_cache(
                    video_id, embeddings
                )

            except Exception:
                logger.exception(
                    f"Cache loading failed: {video_id}"
                )

                print("Rebuilding cache...")

                transcript = None
                vector_store = None

        else:
            print(f"Cache MISS: {video_id}")

        # Fetch and process video if cache is unavailable
        if transcript is None or vector_store is None:

            transcript = fetch_transcript(video_id)

            chunks = create_chunks(
                transcript, video_id
            )

            vector_store = create_vector_store(
                chunks, embeddings
            )

            # Save transcript and FAISS index
            try:
                save_cache(
                    video_id,
                    transcript,
                    vector_store
                )

                print(f"Cache saved: {video_id}")

            except Exception:
                logger.exception("Failed to save cache")

        else:
            # Recreate chunks for BM25 retrieval
            chunks = create_chunks(
                transcript, video_id
            )

        # Build hybrid retriever with reranking
        retriever = create_reranked_retriever(
            vector_store, chunks, reranker
        )

        # Build RAG chain
        rag_chain = create_rag_chain(
            retriever, llm
        )

        # Create conversational chatbot
        chatbot = ConversationalRAG(
            rag_chain, llm
        )

        # Generate unique session ID
        session_id = str(uuid4())

        sessions[session_id] = {
            "video_id": video_id,
            "transcript": transcript,
            "chatbot": chatbot
        }

        return VideoResponse(
            session_id=session_id,
            video_id=video_id,
            message="Video processed successfully"
        )

    except Exception:
        logger.exception("Video ingestion failed")

        raise HTTPException(
            status_code=500,
            detail="Failed to process video"
        )


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):

    if request.session_id not in sessions:
        raise HTTPException(
            status_code=404,
            detail="Session not found"
        )

    session = sessions[request.session_id]
    chatbot = session["chatbot"]

    try:
        answer = chatbot.chat(request.question)

        return ChatResponse(answer=answer)

    except Exception:
        logger.exception("Chat error")

        raise HTTPException(
            status_code=500,
            detail="Failed to generate answer"
        )


@app.post("/summarize", response_model=SummaryResponse)
def summarize(request: SummaryRequest):

    if request.session_id not in sessions:
        raise HTTPException(
            status_code=404,
            detail="Session not found"
        )

    session = sessions[request.session_id]
    transcript = session["transcript"]

    try:
        summary = summarize_video(transcript, llm)

        return SummaryResponse(summary=summary)

    except Exception:
        logger.exception("Summarization error")

        raise HTTPException(
            status_code=500,
            detail="Failed to summarize video"
        )


@app.post("/clear-history")
def clear_history(request: ClearHistoryRequest):

    if request.session_id not in sessions:
        raise HTTPException(
            status_code=404,
            detail="Session not found"
        )

    session = sessions[request.session_id]

    session["chatbot"].clear_history()

    return {"message": "Chat history cleared successfully"}
