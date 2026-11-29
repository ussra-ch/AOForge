import re
from sentence_transformers import SentenceTransformer, util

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


def search_chunks_semantic(query, chunks, model, limit=2, min_score=0.4):
    if not chunks:
        return []

    query_embedding = model.encode(query, convert_to_tensor=True)
    chunk_embeddings = model.encode(chunks, convert_to_tensor=True)

    scores = util.cos_sim(query_embedding, chunk_embeddings)[0]

    ranked = sorted(
        zip(scores.tolist(), chunks),
        key=lambda item: item[0],
        reverse=True,
    )

    return [
        (score, chunk)
        for score, chunk in ranked[:limit]
        if score >= min_score
    ]


def search_chunks_hybrid(query, chunks, model, limit=2):
    keyword_matches = search_chunks(query, chunks, limit=limit)
    semantic_matches = search_chunks_semantic(
        query, chunks, model, limit=limit
    )

    combined = list(keyword_matches)

    for score, chunk in semantic_matches:
        if chunk not in combined:
            combined.append(chunk)

    return combined


def rerank_chunks(query, chunks, reranker, limit=2):
    if not chunks:
        return []

    pairs = [(query, chunk) for chunk in chunks]
    scores = reranker.predict(pairs)

    ranked = sorted(
        zip(scores, chunks),
        key=lambda item: item[0],
        reverse=True,
    )

    return [chunk for score, chunk in ranked[:limit]]


if __name__ == "__main__":
    with open("company.txt", encoding="utf-8") as file:
        company_text = file.read()

    chunks = split_into_chunks(company_text)
    results = search_chunks("attestation fiscale", chunks)

    for result in results:
        print(result)