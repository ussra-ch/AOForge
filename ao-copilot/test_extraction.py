from analyzer import extract_requirements, read_tender
from retrieval import search_chunks, split_into_chunks

tender_text, empty_pages = read_tender("tender.pdf")
requirements = extract_requirements(tender_text)

with open("company.txt", encoding="utf-8") as file:
    company_text = file.read()

chunks = split_into_chunks(company_text)

for requirement in requirements:
    print(f"\nExigence : {requirement}")

    matches = search_chunks(requirement, chunks)

    if matches:
        for match in matches:
            print(f"  Extrait trouvé : {match}")
    else:
        print("  Aucun extrait trouvé")