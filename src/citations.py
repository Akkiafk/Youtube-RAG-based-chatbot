import re


def format_docs(docs):
    formatted_docs = []

    for i, doc in enumerate(docs, start=1):
        formatted_docs.append(
            f"[Source {i}]\n{doc.page_content}"
        )

    return "\n\n".join(formatted_docs)


def format_timestamp(seconds):
    seconds = int(seconds)
    minutes, seconds = divmod(seconds, 60)

    return f"{minutes:02d}:{seconds:02d}"


def replace_citations(answer, docs):
    answer = re.sub(
    r"\[(Source\s+\d+(?:\s*,\s*Source\s+\d+)+)\]",
    lambda match: " ".join(
        f"[Source {n}]"
        for n in re.findall(r"\d+", match.group(1))
    ),
    answer)

    def replace(match):
        index = int(match.group(1)) - 1

        if not 0 <= index < len(docs):
            return "[Invalid source]"

        doc = docs[index]

        video_id = doc.metadata["video_id"]
        start = int(doc.metadata["start"])

        timestamp = format_timestamp(start)

        url = (
            f"https://www.youtube.com/watch"
            f"?v={video_id}&t={start}s"
        )

        return f"[{timestamp}]({url})"

    return re.sub(r"\[Source (\d+)\]", replace, answer)


def verify_citation_links(answer, docs):
    cited_links = re.findall(
        r"https://www\.youtube\.com/watch\?v=([\w-]+)&t=(\d+)s?",
        answer
    )

    valid_sources = {
        (
            doc.metadata["video_id"],
            int(doc.metadata["start"])
        )
        for doc in docs
    }

    return {
        "total_citations": len(cited_links),
        "valid_citations": sum(
            (video_id, int(timestamp)) in valid_sources
            for video_id, timestamp in cited_links
        )
    }