# Méthode de la veille des essais et projets Filovirus

La page `suivi-filovirus/` est produite chaque semaine par Claude (Anthropic), lancé par une tâche planifiée. Ce dossier contient tout ce qui guide ce travail, exporté à chaque mise à jour pour que la méthode reste lisible et reproductible.

- `prompts/suivi-essais-filovirus.md` : la consigne de la tâche planifiée (périmètre, essais et projets suivis, étapes, règles). Adresses e-mail masquées.
- `skills/recherche-essais-cliniques/` : méthode de recherche des inclusions, statuts et nouveaux essais (registres, promoteurs, rapports officiels, presse), et classement des chiffres en officiels ou secondaires selon leur origine. `references/filovirus.md` donne les sources propres aux filovirus.
- `skills/rendu-essais-filovirus/` : format des données (`references/schema.md`), script de vérification et de rendu (`scripts/render.py`) et gabarit de la page (`assets/template.html`).

Un skill est un dossier d'instructions que Claude charge au moment d'une tâche ; le fichier `SKILL.md` en est le point d'entrée.

## Déroulé hebdomadaire

1. Recherche, essai par essai et projet par projet, selon `recherche-essais-cliniques`.
2. Mise à jour des données et rendu de la page selon `rendu-essais-filovirus`.
3. Publication sur claude.ai et dans ce dépôt (`outils/publier_suivi.py`), mise à jour du document des sources, envoi par e-mail.

Règle constante : aucun chiffre, nom, date ou numéro inventé ; une information introuvable reste vide (`n.d.`).
