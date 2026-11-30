import streamlit as st
from analyzer import read_tender
import hashlib
from agent import Agent
from sentence_transformers import SentenceTransformer
from openai import APIError, APIConnectionError
from workflow import build_workflow
from sentence_transformers import CrossEncoder

if "conversation" not in st.session_state:
    st.session_state.conversation = []


@st.cache_resource
def load_embedding_model():
    return SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")

@st.cache_resource
def load_reranker():
    return CrossEncoder("cross-encoder/mmarco-mMiniLMv2-L12-H384-v1")


st.title("AO Copilot")
st.write("Analysez un appel d'offres avec les informations de votre entreprise.")

tender_file = st.file_uploader("Choisissez un appel d'offres en PDF", type="pdf")

company_file = st.file_uploader(
    "Choisissez les informations de l'entreprise",
    type="txt",
)

company_text = ""

if company_file is not None:
    file_bytes = company_file.getvalue()
    file_hash = hashlib.sha256(file_bytes).hexdigest()

    if st.session_state.get("company_hash") != file_hash:
        st.session_state.conversation = []
        st.session_state.company_hash = file_hash

    company_text = file_bytes.decode("utf-8")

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
                model = load_embedding_model()
                workflow = build_workflow()

                workflow_result = workflow.invoke({
                    "tender_text": tender_text,
                    "company_text": company_text,
                    "company_filename": company_file.name,
                    "embedding_model": model,
                    "plan": [],
                    "evidence": [],
                    "report": "",
                    "reranker": load_reranker(),
                })

                result = workflow_result["report"]
                with st.expander("Voir le plan d'analyse"):
                    for step in workflow_result["plan"]:
                        if step["action"] == "search_company_documents":
                            st.write(f"- Rechercher des preuves pour : {step['requirement']}")
                        elif step["action"] == "record_tender_info":
                            st.write(f"- Noter l'information de l'AO : {step['requirement']}")

            st.markdown(result)

            st.download_button(
                label="Télécharger le résultat",
                data=result,
                file_name="analyse_ao.md",
                mime="text/markdown",
            )
        except ValueError as error:
            st.error(str(error))
        except (APIError, APIConnectionError) as error:
            st.error(f"Erreur du modèle : {error}")
        except Exception as error:
            print("Analysis error:", type(error).__name__, str(error))
            st.error("L'analyse a échoué. Consultez le terminal.")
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
                answer = agent.run_with_search(
                    question,
                    company_text,
                    model,
                    history=st.session_state.conversation,
                )

                st.session_state.conversation.append({
                    "role": "user",
                    "content": question,
                })
                st.session_state.conversation.append({
                    "role": "assistant",
                    "content": answer,
                })

            st.write(answer)

        except (APIError, APIConnectionError):
            st.error(
                "Impossible de contacter le modèle. "
                "Vérifiez votre connexion ou réessayez dans quelques instants."
            )