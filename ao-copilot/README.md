# AO Copilot

AO Copilot est un prototype d'assistant pour analyser un appel d'offres
et comparer ses exigences aux informations fournies par une entreprise.

## Fonctionnalités

- Lecture d'un appel d'offres PDF contenant du texte.
- Extraction des exigences et de la date limite.
- Recherche d'extraits pertinents dans un fichier entreprise `.txt`.
- Génération d'un tableau avec statuts, justifications et sources.
- Téléchargement du résultat au format Markdown.
- Questions sur l'entreprise avec un outil de recherche appelé
  par le modèle via function calling.
- Recherche hybride : mots-clés et similarité sémantique avec
  sentence-transformers.

## Technologies

- Python et Streamlit
- pypdf pour lire les PDF
- OpenRouter pour accéder à un modèle de langage
- Recherche par mots-clés pour retrouver les extraits
- La recherche ne comprend pas toujours les synonymes ou les formulations
  différentes. Par exemple, « sauvegardées quotidiennement » ne correspond
  pas nécessairement à « sauvegarde chaque jour ».
- La recherche sémantique peut manquer des preuves ou retourner des
  extraits non pertinents. Son seuil de similarité est expérimental.
- Le modèle d'embedding est téléchargé au premier lancement et nécessite
  une connexion Internet.

## Installation

Créer et activer un environnement virtuel :

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt


## Fonctionnement

```text
Appel d'offres PDF ──> Extraction du texte et des exigences
                                  │
                                  ▼
Fichier entreprise ──> Découpage en paragraphes
                                  │
                                  ▼
                       Recherche par mots-clés
                                  │
                                  ▼
             Génération du rapport avec OpenRouter
                                  │
                                  ▼
                  Tableau consultable et téléchargeable
```

## Composant réutilisable

La classe `Agent` dans `agent.py` centralise l'appel au modèle.
Elle accepte un prompt système et un nom de modèle, puis envoie
un message utilisateur. Elle est utilisée pour extraire les exigences
et générer le rapport.

Ce composant est une base réutilisable pour les appels au modèle ;
Le composant propose aussi une méthode qui permet au modèle de demander
une recherche dans les informations de l'entreprise. Il ne gère pas
encore la mémoire ni les patterns ReAct ou planner-executor.