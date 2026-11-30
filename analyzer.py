
from prompts import TENDER_ANALYSIS_PROMPT
from pypdf import PdfReader
from retrieval import search_chunks, split_into_chunks
import json
from agent import Agent
from retrieval import search_chunks_hybrid, split_into_chunks


def read_tender(pdf_file):
    reader = PdfReader(pdf_file)
    pages = []
    empty_pages = []
    for page_number, page in enumerate(reader.pages, start=1):
        text = (page.extract_text() or "").strip()

        if text:
            pages.append(f"--- Page {page_number} ---\n{text}")
        else:
            empty_pages.append(page_number)

    if not pages:
        raise ValueError(
            "Aucun texte lisible dans le PDF. "
            "Le document est peut-être une image ou un scan."
        )

    return "\n\n".join(pages), empty_pages


def analyze_tender(tender_text, company_text, company_filename):
    agent = Agent(system_prompt=TENDER_ANALYSIS_PROMPT)

    user_message = (
        f"APPEL D'OFFRES :\n{tender_text}\n\n"
        f"INFORMATIONS SUR L'ENTREPRISE "
        f"(fichier : {company_filename}) :\n{company_text}"
    )

    return agent.run(user_message)


def extract_requirements(tender_text):
    agent = Agent(
        system_prompt=(
            "Extrais les exigences de l'appel d'offres. "
            "Réponds uniquement avec une liste JSON de chaînes de texte. "
            'Exemple : ["Exigence 1", "Exigence 2"]. '
            "N'inclus pas la date limite de soumission."
        )
    )

    response = agent.run(tender_text)
    try:
        requirements = json.loads(response)
    except json.JSONDecodeError as error:
        raise ValueError(
            "Le modèle n'a pas renvoyé une liste d'exigences valide. "
            "Veuillez réessayer."
        ) from error

    if not isinstance(requirements, list) or not all(
        isinstance(item, str) for item in requirements
    ):
        raise ValueError(
            "Le format des exigences est invalide. Veuillez réessayer."
        )

    return requirements

def retrieve_company_evidence(requirements, company_text, model):
    chunks = split_into_chunks(company_text)
    evidence = []

    for requirement in requirements:
        matches = search_chunks_hybrid(requirement, chunks, model)

        if matches:
            excerpts = "\n".join(f"- {match}" for match in matches)
        else:
            excerpts = "Aucun extrait trouvé."

        evidence.append(
            f"Exigence : {requirement}\n"
            f"Extraits trouvés :\n{excerpts}"
        )

    return "\n\n".join(evidence)
