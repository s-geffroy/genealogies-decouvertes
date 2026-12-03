# Généalogies des découvertes

Frises qui remontent le temps à partir d'une découverte scientifique : une ligne
colorée par famille de travaux, qui converge vers la découverte, sur une échelle de
temps compressée vers le passé. Site statique, sans framework ni service.

## Principes

- Aucun lien, aucune date, aucune attribution inventés : chaque jalon porte une
  référence au texte d'origine, chaque lien son niveau de preuve (dépendance,
  influence attestée, rapprochement, antériorité seule).
- Un travail sans lien qualifié avec la découverte reste visible, sans flèche.
- Les familles et leur convergence sont un regroupement éditorial, pas une causalité.

## Contenu

- `site/` : la page (HTML, CSS, JavaScript). Elle lit `site/data/genealogies.json`.
- `tools/build.py` : construit `site/data/` à partir des lots de données
  (bibliothèque standard Python). Mode `publish` : seulement les généalogies listées
  dans une décision de publication approuvée, jamais de données fictives.
- `recipes/` : une généalogie = un fichier (cible, familles, règle de sélection).
- `fixtures/` : données **fictives** de démonstration du moteur, jamais publiées.
- `tests/` : tests de construction et tests navigateur (Playwright).

## Licences

- Code : MIT (voir `LICENSE`).
- Textes des frises publiées : CC BY 4.0, crédit indiqué dans le pied de page du site.
