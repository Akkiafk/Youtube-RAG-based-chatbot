from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnableLambda

from src.config import LLM_MODEL, LLM_TEMPERATURE
from src.prompts import rag_prompt
from src.citations import format_docs, replace_citations


def load_llm():
    return ChatGoogleGenerativeAI(
        model=LLM_MODEL,
        temperature=LLM_TEMPERATURE
    )


def create_rag_chain(retriever, llm):

    generation_chain = (
        rag_prompt
        | llm
        | StrOutputParser()
    )

    def answer_question(question):

        docs = retriever.invoke(question)

        if not docs:
            return "This information is not available in the video."

        context = format_docs(docs)

        answer = generation_chain.invoke({
            "context": context,
            "question": question
        })

        return replace_citations(answer, docs)

    return RunnableLambda(answer_question)