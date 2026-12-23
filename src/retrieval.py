from collections import defaultdict

from langchain_community.retrievers import BM25Retriever
from sentence_transformers import CrossEncoder
from langchain_core.runnables import RunnableLambda

from src.config import (
    RERANKER_MODEL,
    TOP_K,
    FETCH_K,
    MMR_LAMBDA,
    RRF_K,
    RERANK_THRESHOLD
)


def load_reranker():
    return CrossEncoder(RERANKER_MODEL)


def create_retrievers(vector_store, chunks):

    mmr_retriever = vector_store.as_retriever(
        search_type="mmr",
        search_kwargs={
            "k": TOP_K,
            "fetch_k": FETCH_K,
            "lambda_mult": MMR_LAMBDA
        }
    )

    bm25_retriever = BM25Retriever.from_documents(chunks)
    bm25_retriever.k = TOP_K

    return mmr_retriever, bm25_retriever


def hybrid_search(
    question,
    mmr_retriever,
    bm25_retriever,
    k=TOP_K,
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

            doc_id = (
                doc.metadata["video_id"],
                doc.metadata["start"],
                doc.metadata["end"]
            )

            scores[doc_id] += 1 / (rrf_k + rank)
            documents[doc_id] = doc

    ranked_ids = sorted(
        scores, key=scores.get, reverse=True
    )

    return [documents[i] for i in ranked_ids[:k]]


def reranked_search(
    question,
    mmr_retriever,
    bm25_retriever,
    reranker,
    k=TOP_K,
    threshold=RERANK_THRESHOLD
):

    docs = hybrid_search(
        question,
        mmr_retriever,
        bm25_retriever,
        k=16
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

    filtered = [
        doc for doc, score in ranked
        if score >= threshold
    ]

    return filtered[:k]


def create_reranked_retriever(
    vector_store, chunks, reranker
):

    mmr_retriever, bm25_retriever = create_retrievers(
        vector_store, chunks
    )

    return RunnableLambda(
        lambda question: reranked_search(
            question,
            mmr_retriever,
            bm25_retriever,
            reranker
        )
    )