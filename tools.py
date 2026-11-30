from retrieval import search_chunks, split_into_chunks
from retrieval import search_chunks_hybrid, split_into_chunks

SEARCH_TOOL = {
    "type": "function",
    "function": {
        "name": "search_company_documents",
        "description": (
            "Recherche des extraits pertinents dans les documents "
            "de l'entreprise pour une exigence d'appel d'offres."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "L'exigence ou les mots à rechercher.",
                },
            },
            "required": ["query"],
            "additionalProperties": False,
        },
    },
}

def search_company_documents(query, company_text, model):
    chunks = split_into_chunks(company_text)
    matches = search_chunks_hybrid(query, chunks, model)

    if not matches:
        return "Aucun extrait trouvé."

    return "\n\n".join(matches)