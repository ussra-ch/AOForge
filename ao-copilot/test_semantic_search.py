from sentence_transformers import SentenceTransformer, util

model = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")

requirement = "Les données doivent être sauvegardées quotidiennement."

company_excerpts = [
    "Nous réalisons une sauvegarde chaque jour.",
    "Nous développons des plateformes web en français et en arabe.",
    "L'entreprise possède une attestation fiscale valide.",
]

requirement_embedding = model.encode(requirement, convert_to_tensor=True)
excerpt_embeddings = model.encode(company_excerpts, convert_to_tensor=True)

scores = util.cos_sim(requirement_embedding, excerpt_embeddings)[0]

for excerpt, score in zip(company_excerpts, scores):
    print(f"{score.item():.3f} — {excerpt}")