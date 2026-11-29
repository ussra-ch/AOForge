from sentence_transformers import CrossEncoder
from retrieval import rerank_chunks

model = CrossEncoder("cross-encoder/mmarco-mMiniLMv2-L12-H384-v1")

requirement = "Les données doivent être sauvegardées quotidiennement."

excerpts = [
    "Atlas Digital développe des plateformes web.",
    "Nous réalisons une sauvegarde chaque jour.",
    "L'entreprise possède une attestation fiscale valide.",
]

results = rerank_chunks(requirement, excerpts, model)

for excerpt in results:
    print(excerpt)