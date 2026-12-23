from src.ingestion import fetch_transcript, create_chunks
from src.embeddings import load_embeddings, create_vector_store
from src.retrieval import load_reranker, create_reranked_retriever
from src.rag import load_llm, create_rag_chain
from src.conversation import ConversationalRAG

video_id = "BgeNDG5jD60"

print("Fetching transcript...")
transcript = fetch_transcript(video_id)

print("Creating chunks...")
chunks = create_chunks(transcript, video_id)

print("Creating vector store...")
embeddings = load_embeddings()
store = create_vector_store(chunks, embeddings)

print("Building retriever...")
reranker = load_reranker()
retriever = create_reranked_retriever(store, chunks, reranker)

print("Building RAG chain...")
llm = load_llm()
rag_chain = create_rag_chain(retriever, llm)

chatbot = ConversationalRAG(rag_chain, llm)

print("\nChatbot is ready! Type 'exit' to quit.\n")

while True:
    question = input("You: ").strip()

    if question.lower() == "exit":
        break

    if not question:
        continue

    answer = chatbot.chat(question)
    print(f"\nBot: {answer}\n")