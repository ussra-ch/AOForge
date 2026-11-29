import re

STOP_WORDS = {
    "a", "au", "aux", "ce", "ces", "d", "dans", "de", "des", "doit",
    "du", "en", "est", "et", "être", "la", "le", "les", "l", "ou",
    "par", "pour", "que", "qui", "se", "sur", "un", "une",
}


def split_into_chunks(text):
    paragraphs = text.split("\n\n")
    chunks = []

    for paragraph in paragraphs:
        paragraph = paragraph.strip()

        if paragraph:
            chunks.append(paragraph)

    return chunks

def search_chunks(query, chunks, limit=2):
    query_words = set(re.findall(r"\w+", query.lower())) - STOP_WORDS

    scored_chunks = []

    for chunk in chunks:
        chunk_words = set(re.findall(r"\w+", chunk.lower()))
        score = len(query_words & chunk_words)

        if score > 0:
            scored_chunks.append((score, chunk))

    scored_chunks.sort(key=lambda item: item[0], reverse=True)

    return [chunk for score, chunk in scored_chunks[:limit]]


if __name__ == "__main__":
    with open("company.txt", encoding="utf-8") as file:
        company_text = file.read()

    chunks = split_into_chunks(company_text)
    results = search_chunks("attestation fiscale", chunks)

    for result in results:
        print(result)