
# YouTube RAG Chatbot

A full-stack, conversational Retrieval-Augmented Generation (RAG) application that enables users to interact with YouTube videos through natural language queries, context-grounded responses, timestamp citations, and comprehensive video summaries.

The application combines semantic search, keyword-based retrieval, cross-encoder reranking, and neighbouring chunk expansion to retrieve relevant information from video transcripts.

## Features

- **YouTube Transcript Ingestion:** Process YouTube videos directly through their URLs.
- **Conversational Question Answering:** Ask questions and follow-up queries about video content.
- **Hybrid Retrieval:** Combine semantic search using MMR with keyword-based BM25 retrieval.
- **Reciprocal Rank Fusion:** Merge retrieval results from multiple search strategies.
- **Cross-Encoder Reranking:** Rank candidate documents based on query relevance.
- **Neighbour Chunk Expansion:** Retrieve surrounding transcript segments to improve contextual coverage.
- **Timestamp Citations:** Navigate to relevant sections of the original video.
- **Video Summarization:** Generate comprehensive summaries using a map-reduce approach.
- **Conversational Memory:** Maintain conversation history and rewrite follow-up questions into standalone queries.
- **Persistent FAISS Caching:** Reuse previously generated vector indexes through versioned local caching.
- **Full-Stack Interface:** React frontend integrated with a FastAPI backend.

## System Architecture

```mermaid
flowchart TD
    U[User] --> FE[React Frontend]
    FE <-->|REST API| API[FastAPI Backend]

    API --> I[Video Ingestion]
    I --> C{Cache Available?}

    C -->|No| YT[YouTube Transcript API]
    YT --> TS[Timestamp-Aware Transcript]
    TS --> CH[Text Chunking]
    CH --> EM[Hugging Face Embeddings]
    EM --> VS[FAISS Vector Store]
    VS --> PC[(Persistent Cache)]

    C -->|Yes| PC
    PC --> VS
    PC --> TR[Cached Transcript]
    TS --> TR

    API --> Q[User Question]
    Q --> CM[Conversational Memory]
    CM --> QR[Standalone Query Rewriting]

    QR --> MMR[MMR Semantic Retrieval]
    QR --> BM[BM25 Keyword Retrieval]
    VS --> MMR
    TR --> BM

    MMR --> RRF[Reciprocal Rank Fusion]
    BM --> RRF
    RRF --> RR[Cross-Encoder Reranking]
    RR --> NE[Neighbour Chunk Expansion]
    NE --> CT[Retrieved Context]

    CT --> LLM[Google Gemini]
    QR --> LLM
    LLM --> CIT[Timestamp Citation Processing]
    CIT --> API

    API --> SUM[Map-Reduce Summarization]
    TR --> SUM
    SUM --> GEM[Google Gemini]
    GEM --> API
```

## RAG Retrieval Pipeline

The application implements a multi-stage retrieval pipeline rather than relying solely on vector similarity search.

| Stage | Technique | Purpose |
|---|---|---|
| 1 | Query Rewriting | Resolve conversational references |
| 2 | MMR | Retrieve diverse, semantically relevant chunks |
| 3 | BM25 | Retrieve keyword-relevant chunks |
| 4 | Reciprocal Rank Fusion | Combine semantic and lexical rankings |
| 5 | Cross-Encoder Reranking | Refine candidate relevance |
| 6 | Neighbour Expansion | Recover surrounding transcript context |
| 7 | LLM Generation | Generate context-grounded responses |
| 8 | Citation Processing | Attach video timestamp references |

The current retrieval configuration uses up to 25 candidates from each retrieval strategy, fuses up to 30 unique candidates, reranks the top candidates, and selects eight chunks before neighbour expansion.

## Technology Stack

### AI and Machine Learning

- LangChain
- Google Gemini
- Hugging Face Sentence Transformers
- FAISS
- BM25
- PyTorch
- Cross-Encoder Reranking

### Backend

- Python
- FastAPI
- Uvicorn
- Pydantic
- YouTube Transcript API

### Frontend

- React
- Vite
- Tailwind CSS
- Axios
- Lucide React
- React Markdown

### Development and Deployment

- Git and GitHub
- Vercel
- Python Virtual Environments
- Environment-Based Configuration

## Project Structure

```text
Youtube-RAG-based-chatbot/
│
├── backend/
│   ├── __init__.py
│   ├── main.py
│   └── schemas.py
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── api.js
│   │   └── index.css
│   ├── package.json
│   └── vite.config.js
│
├── src/
│   ├── __init__.py
│   ├── cache.py
│   ├── citations.py
│   ├── config.py
│   ├── conversation.py
│   ├── embeddings.py
│   ├── ingestion.py
│   ├── prompts.py
│   ├── rag.py
│   ├── retrieval.py
│   └── summarization.py
│
├── notebooks/
├── test_pipeline.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation and Local Setup

### Prerequisites

- Python 3.13
- Node.js and npm
- Git
- Google Gemini API key

### 1. Clone the Repository

```bash
git clone https://github.com/Akkiafk/Youtube-RAG-based-chatbot.git
cd Youtube-RAG-based-chatbot
```

### 2. Set Up the Python Environment

```bash
python -m venv .venv
```

Activate the virtual environment.

macOS / Linux:

```bash
source .venv/bin/activate
```

Windows:

```bash
.venv\Scripts\activate
```

Install the backend dependencies:

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Create a `.env` file in the project root:

```env
GOOGLE_API_KEY=your_google_api_key
```

Obtain an API key from [Google AI Studio](https://aistudio.google.com/).

Never commit API keys or environment files to version control.

### 4. Start the Backend

From the project root:

```bash
uvicorn backend.main:app --reload
```

The backend will be available at:

```text
http://127.0.0.1:8000
```

Interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

### 5. Start the Frontend

Open a separate terminal:

```bash
cd frontend
npm install
npm run dev
```

The frontend will be available at:

```text
http://localhost:5173
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Check backend availability |
| POST | `/ingest` | Process a YouTube video and initialize a session |
| POST | `/chat` | Generate a context-grounded conversational response |
| POST | `/summarize` | Generate a comprehensive video summary |
| POST | `/clear-history` | Reset conversation history |

## Persistent Vector Caching

The application stores generated FAISS indexes and transcript data locally to avoid redundant embedding computation.

The cache is versioned using a configuration signature derived from:

- Embedding model
- Chunk size
- Chunk overlap
- Cache version

Changes to these parameters invalidate the corresponding cache lookup, preventing incompatible indexes from being reused.

## Deployment Status

| Component | Status |
|---|---|
| React Frontend | Deployed on Vercel |
| FastAPI Backend | Functional locally |
| Permanent Backend Hosting | Planned |
| End-to-End Local Application | Functional |

The frontend is deployed on Vercel. Permanent backend hosting is currently pending due to the memory requirements of locally hosted embedding and reranking models.

For full application functionality, follow the local setup instructions.

## Current Limitations

- Transcript availability depends on YouTube caption support.
- YouTube may restrict transcript requests from cloud-hosted IP addresses.
- Local embedding and reranking models require sufficient CPU and memory resources.
- Conversation sessions are currently maintained in server memory.
- Generated responses depend on the quality and coverage of retrieved transcript segments.
- Formal retrieval and generation benchmarks have not yet been completed.

## Future Improvements

- Permanent cloud backend deployment
- Quantitative RAG evaluation and benchmarking
- Retrieval parameter optimization
- Automated testing and CI/CD
- Docker-based deployment
- Chrome extension integration
- Enhanced frontend experience
- Multi-video question answering

## Learning Outcomes

This project explores the practical implementation of:

- Retrieval-Augmented Generation
- Dense and sparse information retrieval
- Embedding-based semantic search
- Cross-encoder reranking
- Context-aware document retrieval
- Conversational query rewriting
- Vector index persistence
- Map-reduce summarization
- REST API development
- Full-stack AI application development

## Author

**Aakash Mandal**

Engineering student at Delhi Technological University (DTU).

[GitHub](https://github.com/Akkiafk)

