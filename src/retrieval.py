from collections import defaultdict

from langchain_community.retrievers import BM25Retriever
from sentence_transformers import CrossEncoder
from langchain_core.runnables import RunnableLambda

from src.config import (
    RERANKER_MODEL,
    FETCH_K,
    MMR_LAMBDA,
    RRF_K
)


CANDIDATE_K = 25
HYBRID_K = 30
FINAL_K = 8
NEIGHBOR_WINDOW = 1


def load_reranker():
    return CrossEncoder(RERANKER_MODEL)


def document_id(doc):
    return (
        doc.metadata["video_id"],
        doc.metadata["start"],
        doc.metadata["end"]
    )


def create_retrievers(vector_store, chunks):

    candidate_k = min(CANDIDATE_K, len(chunks))

    mmr_retriever = vector_store.as_retriever(
        search_type="mmr",
        search_kwargs={
            "k": candidate_k,
            "fetch_k": max(FETCH_K, candidate_k),
            "lambda_mult": MMR_LAMBDA
        }
    )

    bm25_retriever = BM25Retriever.from_documents(chunks)
    bm25_retriever.k = candidate_k

    return mmr_retriever, bm25_retriever


def hybrid_search(
    question,
    mmr_retriever,
    bm25_retriever,
    k=HYBRID_K,
    rrf_k=RRF_K
):

    results = [
        mmr_retriever.invoke(question),
        bm25_retriever.invoke(question)
    ]

    scores = defaultdict(float)
    documents = {}

    for docs in results:
        for rank, doc in enumerate(docs, start=1):

            doc_id = document_id(doc)

            scores[doc_id] += 1 / (rrf_k + rank)
            documents[doc_id] = doc

    ranked_ids = sorted(
        scores,
        key=scores.get,
        reverse=True
    )

    return [documents[i] for i in ranked_ids[:k]]


def reranked_search(
    question,
    mmr_retriever,
    bm25_retriever,
    reranker,
    k=FINAL_K
):

    docs = hybrid_search(
        question,
        mmr_retriever,
        bm25_retriever
    )

    if not docs:
        return []

    pairs = [
        (question, doc.page_content)
        for doc in docs
    ]

    scores = reranker.predict(pairs)

    ranked = sorted(
        zip(docs, scores),
        key=lambda x: x[1],
        reverse=True
    )

    return [doc for doc, score in ranked[:k]]


def expand_neighbors(
    retrieved_docs,
    chunks,
    window=NEIGHBOR_WINDOW
):

    ordered_chunks = sorted(
        chunks,
        key=lambda doc: doc.metadata["start"]
    )

    positions = {
        document_id(doc): i
        for i, doc in enumerate(ordered_chunks)
    }

    expanded = {}

    for doc in retrieved_docs:

        expanded[document_id(doc)] = doc

        index = positions.get(document_id(doc))

        if index is None:
            continue

        start = max(0, index - window)
        end = min(len(ordered_chunks), index + window + 1)

        for neighbor in ordered_chunks[start:end]:
            expanded[document_id(neighbor)] = neighbor

    return sorted(
        expanded.values(),
        key=lambda doc: doc.metadata["start"]
    )


def create_reranked_retriever(
    vector_store, chunks, reranker
):

    mmr_retriever, bm25_retriever = create_retrievers(
        vector_store, chunks
    )

    def retrieve(question):

        docs = reranked_search(
            question,
            mmr_retriever,
            bm25_retriever,
            reranker
        )

        expanded_docs = expand_neighbors(docs, chunks)

        print(f"\nQuestion: {question}")
        print(f"Reranked chunks: {len(docs)}")
        print(f"Expanded chunks: {len(expanded_docs)}")

        return expanded_docs

    return RunnableLambda(retrieve)