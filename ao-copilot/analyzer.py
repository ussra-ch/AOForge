import os

from prompts import TENDER_ANALYSIS_PROMPT
from dotenv import load_dotenv
from openai import OpenAI
from pypdf import PdfReader

load_dotenv()


def read_tender(pdf_file):
    reader = PdfReader(pdf_file)
    pages = []

    for page_number, page in enumerate(reader.pages, start=1):
        text = (page.extract_text() or "").strip()

        if text:
            pages.append(f"--- Page {page_number} ---\n{text}")

    if not pages:
        raise ValueError(
            "Aucun texte lisible dans le PDF. "
            "Le document est peut-être une image ou un scan."
        )

    return "\n\n".join(pages)


def analyze_tender(tender_text, company_text, company_filename):
    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=os.getenv("OPENROUTER_API_KEY"),
    )

    response = client.chat.completions.create(
        model="openrouter/free",
        messages=[
            {
                "role": "system",
                "content": TENDER_ANALYSIS_PROMPT,
            },
            {
                "role": "user",
                "content": (
                    f"APPEL D'OFFRES :\n{tender_text}\n\n"
                    f"INFORMATIONS SUR L'ENTREPRISE "
                    f"(fichier : {company_filename}) :\n{company_text}"
                ),
            },
        ],
    )

    return response.choices[0].message.content