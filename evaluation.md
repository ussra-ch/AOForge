# Évaluation — AO Copilot

## Données utilisées

- Appel d'offres : tender.pdf
- Informations entreprise : company.txt

## Résultats attendus

| Élément | Résultat attendu |
|---|---|
| Date limite | 30 juin 2027, page 1 |
| Français et arabe | Évidence trouvée |
| Téléversement PDF | Évidence trouvée |
| Recherche dans les documents | Évidence trouvée |
| Sauvegarde quotidienne | Aucune preuve trouvée ; vérifier le document complet |
| Trois références similaires | À vérifier : seulement deux références trouvées |
| Attestation fiscale | Évidence trouvée |


## Cas 2 — Formulations différentes

Ajouter au fichier entreprise, dans un paragraphe séparé :

> Nous réalisons une sauvegarde chaque jour.

Résultat attendu : pour l'exigence « Les données doivent être
sauvegardées quotidiennement », le rapport indique « Évidence trouvée »
et cite cette phrase.

Résultat observé : à compléter après chaque test.

## Cas 3 — Questions avec l'outil de recherche

Question : Les données sont-elles sauvegardées quotidiennement ?

- Avec « Nous réalisons une sauvegarde chaque jour » :
  réponse attendue : une preuve de sauvegarde quotidienne est trouvée.
- Sans information sur les sauvegardes :
  réponse attendue : aucune preuve n'a été trouvée.

Résultat observé : les deux cas ont donné la réponse attendue.


## Cas 4 — Reranking

Exigence : sauvegarde quotidienne des données.

Avant reranking, l'extrait pertinent « Nous réalisons une sauvegarde
chaque jour » était en troisième position. Après reranking, il était
en première position.

Limite observée : un deuxième extrait non pertinent a été conservé.
Ce résultat provient d'un seul exemple contrôlé.

## Cas 5 — Mémoire de conversation

1. Demander si l'entreprise possède une attestation fiscale.
2. Demander ensuite : « Est-elle valide ? »

Résultat attendu : l'assistant comprend que « elle » désigne
l'attestation fiscale et cite l'information pertinente.

Résultat observé : réponse correcte lors du test manuel.