from agent import Agent

with open("company.txt", encoding="utf-8") as file:
    company_text = file.read()

agent = Agent(
    system_prompt=(
        "Tu réponds aux questions sur l'entreprise. "
        "Utilise l'outil de recherche pour trouver les informations "
        "avant de répondre. N'invente rien."
    )
)

answer = agent.run_with_search(
    "L'entreprise possède-t-elle une attestation fiscale valide ?",
    company_text,
)

print(answer)