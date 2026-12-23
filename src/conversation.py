from langchain_core.messages import HumanMessage, AIMessage
from langchain_core.output_parsers import StrOutputParser

from src.prompts import rewrite_prompt


class ConversationalRAG:

    def __init__(self, rag_chain, llm):
        self.rag_chain = rag_chain
        self.chat_history = []

        self.rewrite_chain = (
            rewrite_prompt
            | llm
            | StrOutputParser()
        )

    def chat(self, question):

        if self.chat_history:
            rewritten_question = self.rewrite_chain.invoke({
                "chat_history": self.chat_history[-10:],
                "question": question
            })
        else:
            rewritten_question = question

        answer = self.rag_chain.invoke(rewritten_question)

        self.chat_history.append(
            HumanMessage(content=question)
        )

        self.chat_history.append(
            AIMessage(content=answer)
        )

        return answer

    def clear_history(self):
        self.chat_history.clear()

    def get_history(self):
        return self.chat_history.copy()