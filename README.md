# Généalogies des découvertes

Frises qui remontent le temps à partir d'une découverte scientifique : une ligne
colorée par famille de travaux, qui converge vers la découverte, sur une échelle de
temps compressée vers le passé. Site statique, sans framework ni service.

En ligne : https://s-geffroy.github.io/genealogies-decouvertes/

- `#/` : catalogue chronologique, recherche et filtre par catégorie (découverte, invention, service) ;
- `#/g/<id>` : une frise ; `#/g/<id>/<jalon>` : la fiche d'un jalon (référence d'origine, liens) ;
- `#/arbre` : le grand arbre. Un trait A → B signifie que la cible de la frise A figure parmi les
  travaux de la frise B ; il est tiré des recettes, jamais déduit, et ne prouve pas une influence.

## Principes

- Aucun lien, aucune date, aucune attribution inventés : chaque jalon porte une
  référence au texte d'origine, chaque lien son niveau de preuve (dépendance,
  influence attestée, rapprochement, antériorité seule).
- Un travail sans lien qualifié avec la découverte reste visible, sans flèche.
- Les familles et leur convergence sont un regroupement éditorial, pas une causalité.

## Contenu

- `site/` : la page (HTML, CSS, JavaScript). Elle lit `site/data/genealogies.json` et
  `site/data/manifest.json`, versionnés dans ce dépôt : ce sont les données publiées.
- `tools/build.py` : construit les données à partir des lots (bibliothèque standard Python).
  Mode `publish` : seulement les généalogies et objets listés dans une décision de publication
  approuvée, jamais de données fictives.
- `tools/check_public.py` : contrôle avant déploiement (workflow Pages) : liste blanche des
  fichiers, export approuvé (ni essai ni fictif), empreinte, aucun champ interne, URL en https.
- `recipes/` : une généalogie = un fichier (cible, `kind`, familles, règle de sélection).
- `fixtures/` : données **fictives** de démonstration du moteur, jamais publiées.
- `tests/` : tests de construction et tests navigateur (Playwright). Ils lisent les lots de
  données du dépôt de travail (non publiés) et ne s'exécutent donc pas depuis ce dépôt seul.

## Licences

- Code : MIT (voir `LICENSE`).
- Textes des frises publiées : CC BY 4.0, crédit indiqué dans le pied de page du site.
