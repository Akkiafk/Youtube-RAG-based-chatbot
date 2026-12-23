from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.output_parsers import StrOutputParser

from src.prompts import map_prompt, reduce_prompt


def summarize_video(transcript_list, llm):

    full_transcript = " ".join(
        snippet.text for snippet in transcript_list
    )

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=12000,
        chunk_overlap=300
    )

    summary_chunks = splitter.split_text(full_transcript)

    map_chain = map_prompt | llm | StrOutputParser()
    reduce_chain = reduce_prompt | llm | StrOutputParser()

    partial_summaries = []

    for chunk in summary_chunks:
        summary = map_chain.invoke({"text": chunk})
        partial_summaries.append(summary)

    combined_summaries = "\n\n".join(partial_summaries)

    final_summary = reduce_chain.invoke({
        "summaries": combined_summaries
    })

    return final_summary
