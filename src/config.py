import os
from pathlib import Path
from dotenv import load_dotenv

# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Load environment variables
load_dotenv(BASE_DIR / ".env")

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

# Model configuration
LLM_MODEL = "gemini-3.1-flash-lite"
LLM_TEMPERATURE = 0.2

EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
RERANKER_MODEL = "cross-encoder/ms-marco-MiniLM-L6-v2"

# Chunking configuration
CHUNK_SIZE = 240
CHUNK_OVERLAP = 40

# Retrieval configuration
TOP_K = 8
FETCH_K = 30
MMR_LAMBDA = 0.5
RRF_K = 60
RERANK_THRESHOLD = -6.0

# Summarization configuration
SUMMARY_CHUNK_SIZE = 12000
SUMMARY_CHUNK_OVERLAP = 300