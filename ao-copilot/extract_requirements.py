import os

from dotenv import load_dotenv
from openai import OpenAI
from pypdf import PdfReader

load_dotenv()

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.getenv("OPENROUTER_API_KEY"),
)

reader = PdfReader("tender.pdf")
tender_text = ""

for page_number, page in enumerate(reader.pages, start=1):
    text = page.extract_text() or ""
    tender_text += f"\n--- Page {page_number} ---\n{text}"

with open("company.txt", encoding="utf-8") as file:
    company_text = file.read()

response = client.chat.completions.create(
    model="openrouter/free",
    messages=[
        {
            "role": "system",
            "content": (
                "Tu es un assistant spécialisé dans les appels d'offres. "
                "Compare les exigences de l'appel d'offres aux informations "
                "sur l'entreprise. Présente le résultat sous forme de tableau "
                "avec les colonnes : Exigence, Source AO, Statut, "
                "Justification, Source entreprise. "
                "Indique le numéro de page pour chaque exigence. "
                "Indique 'company.txt' comme source entreprise lorsque "
                "l'information y figure. "
                "Utilise uniquement ces statuts : 'Évidence trouvée', "
                "'Information manquante' ou 'À vérifier'. "
                "Utilise 'Information manquante' si aucune information pertinente "
                "n'est fournie, et 'À vérifier' si elle est insuffisante ou ambiguë. "
                "Utilise uniquement les informations fournies. N'invente rien."
            ),
        },
        {
            "role": "user",
            "content": (
                f"APPEL D'OFFRES :\n{tender_text}\n\n"
                f"INFORMATIONS SUR L'ENTREPRISE :\n{company_text}"
            ),
        },
    ],
)

print(response.choices[0].message.content)