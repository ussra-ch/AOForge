from sentence_transformers import CrossEncoder

from retrieval import rerank_chunks

requirement = "Les données doivent être sauvegardées quotidiennement."

candidates = [
    "Atlas Digital développe des plateformes web.",
    "L'entreprise possède une attestation fiscale valide.",
    "Nous réalisons une sauvegarde chaque jour.",
]

reranker = CrossEncoder("cross-encoder/mmarco-mMiniLMv2-L12-H384-v1")

print("Avant reranking :")
for excerpt in candidates:
    print("-", excerpt)

print("\nAprès reranking :")
for excerpt in rerank_chunks(requirement, candidates, reranker):
    print("-", excerpt)