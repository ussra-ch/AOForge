from sentence_transformers import SentenceTransformer
from retrieval import search_chunks_hybrid
from retrieval import search_chunks_semantic, split_into_chunks

with open("company.txt", encoding="utf-8") as file:
    company_text = file.read()

chunks = [
    "Nous réalisons une sauvegarde chaque jour.",
    "Atlas Digital possède une attestation fiscale valide.",
]
model = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")

query = "Les données doivent être sauvegardées quotidiennement."
results = search_chunks_hybrid(query, chunks, model)

for chunk in results:
    print(f"\nExtrait trouvé : {chunk}")