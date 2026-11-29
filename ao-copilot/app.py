import streamlit as st

from analyzer import analyze_tender, read_tender
from analyzer import (
    analyze_tender,
    extract_requirements,
    read_tender,
    retrieve_company_evidence,
)
from agent import Agent
from sentence_transformers import SentenceTransformer
from openai import APIError, APIConnectionError
@st.cache_resource
def load_embedding_model():
    return SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")

st.title("AO Copilot")
st.write("Analysez un appel d'offres avec les informations de votre entreprise.")

tender_file = st.file_uploader("Choisissez un appel d'offres en PDF", type="pdf")

company_file = st.file_uploader(
    "Choisissez les informations de l'entreprise",
    type="txt",
)

company_text = ""
if company_file is not None:
    company_text = company_file.getvalue().decode("utf-8")

if st.button("Analyser"):
    if tender_file is None or not company_text.strip():
        st.warning("Ajoutez un PDF et les informations de l'entreprise.")
    else:
        try:
            with st.spinner("Analyse en cours..."):
                tender_text, empty_pages = read_tender(tender_file)
                if empty_pages:
                    st.warning(
                        "Certaines pages n'ont pas de texte lisible : "
                        + ", ".join(str(page) for page in empty_pages)
                        + ". L'analyse peut être incomplète."
                    )
                requirements = extract_requirements(tender_text)
                model = load_embedding_model()
                evidence = retrieve_company_evidence(requirements, company_text, model)
                st.text(evidence)
                result = analyze_tender(tender_text, evidence, company_file.name)

            st.markdown(result)

            st.download_button(
                label="Télécharger le résultat",
                data=result,
                file_name="analyse_ao.md",
                mime="text/markdown",
            )
        except ValueError as error:
            st.error(str(error))
        except (APIError, APIConnectionError):
            st.error(
                "Impossible de contacter le modèle. "
                "Vérifiez votre connexion ou réessayez dans quelques instants."
            )
            
st.subheader("Question sur l'entreprise")

question = st.text_input(
    "Posez une question sur les informations de l'entreprise"
)

if st.button("Rechercher une réponse"):
    if not company_text.strip() or not question.strip():
        st.warning("Ajoutez un fichier entreprise et une question.")
    else:
        agent = Agent(
            system_prompt=(
                "Réponds à la question en utilisant l'outil de recherche "
                "dans les informations de l'entreprise. "
                "Si aucune preuve pertinente n'est trouvée, indique-le. "
                "N'invente rien."
                "Dans ta réponse, cite un court extrait exact du résultat de recherche "
                "qui justifie ta réponse. "
                "Si aucune preuve pertinente n'est trouvée, indique-le et précise "
                "que le document complet doit être vérifié. "
            )
        )

        try:
            with st.spinner("Recherche en cours..."):
                model = load_embedding_model()
                answer = agent.run_with_search(question, company_text, model)

            st.write(answer)

        except (APIError, APIConnectionError):
            st.error(
                "Impossible de contacter le modèle. "
                "Vérifiez votre connexion ou réessayez dans quelques instants."
            )