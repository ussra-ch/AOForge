from sentence_transformers import SentenceTransformer

from analyzer import read_tender
from workflow import build_workflow

tender_text, empty_pages = read_tender("tender.pdf")

if empty_pages:
    print("Pages sans texte lisible :", empty_pages)

with open("company.txt", encoding="utf-8") as file:
    company_text = file.read()

model = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")
workflow = build_workflow()

result = workflow.invoke({
    "tender_text": tender_text,
    "company_text": company_text,
    "company_filename": "company.txt",
    "embedding_model": model,
    "plan": [],
    "evidence": [],
    "report": "",
})

print("\n--- Plan ---")
for step in result["plan"]:
    print("-", step)

print("\n--- Rapport ---")
print(result["report"])