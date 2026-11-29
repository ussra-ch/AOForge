# AO Copilot

AO Copilot est un prototype d'assistant pour analyser un appel d'offres
et comparer ses exigences aux informations fournies par une entreprise.

## Fonctionnalités

- Lecture d'un appel d'offres PDF contenant du texte.
- Extraction des exigences et de la date limite.
- Recherche d'extraits pertinents dans un fichier entreprise `.txt`.
- Génération d'un tableau avec statuts, justifications et sources.
- Téléchargement du résultat au format Markdown.

## Technologies

- Python et Streamlit
- pypdf pour lire les PDF
- OpenRouter pour accéder à un modèle de langage
- Recherche par mots-clés pour retrouver les extraits

## Installation

Créer et activer un environnement virtuel :

```bash
python3 -m venv .venv
source .venv/bin/activate