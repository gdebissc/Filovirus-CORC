---
name: "rendu-essais-filovirus"
description: Produit et met à jour la petite application web de suivi des essais cliniques Filovirus (Ebola Bundibugyo, Zaïre, Soudan, Marburg) - barre de progression inclusions/cible, bulle de commentaires et sources au survol, effectifs par bras, bouton Montrer plus avec PIs, sponsors, but, pays, bras et liens, icône de phase 0/I/II/IIA/IIB/III/OBS, bascule FR/EN entre la version française rédigée et sa traduction anglaise. À charger dès qu'il faut afficher, rafraîchir, publier ou modifier le tableau ou l'application des essais Filovirus, y compris depuis la tâche planifiée hebdomadaire, même si la demande dit seulement « mets à jour le suivi des essais ».
---

# Rendu web du suivi des essais Filovirus

Ce skill transforme une liste d'essais (un fichier JSON) en une page web autonome, publiée comme artifact. La page est fixe ; seules les données changent d'une semaine à l'autre. Le travail se fait donc en deux temps : tenir les données à jour, puis lancer le rendu.

## Fichiers

- `scripts/render.py` : vérifie les données et produit la page. `python scripts/render.py donnees.json page.html`.
- `assets/template.html` : la page (mise en forme et comportement). Ne pas la réécrire pour une mise à jour de données.
- `references/schema.md` : le format des données, champ par champ. **Le lire avant d'écrire ou de modifier les données** : il fixe les règles (sources officielles vs secondaires, classement par rubrique, phase 0, bras) dont dépend l'affichage.

## Ce que la page affiche

- Une bascule FR/EN dans l'en-tête : la page est rédigée en français et traduite en anglais, les deux vues affichant exactement les mêmes chiffres, dates et sources (voir « Deux langues » plus bas). Le choix du lecteur est retenu dans son navigateur.
- Trois sections : Vaccins ; Traitements antiviraux et PEP ; Études observationnelles. Filtres par catégorie, par virus, menu déroulant par molécule (alimenté par le champ `molecule`, avec une entrée « Sans produit à l'étude »), et recherche (la recherche porte sur les deux langues).
- La section Vaccins réunit les essais vaccinaux interventionnels et les études observationnelles qui portent sur un vaccin (efficacité en vie réelle, protection croisée) ; leur icône OBS les distingue dans la liste. La section Études observationnelles ne garde que les études sans vaccin à l'étude (histoire naturelle, cohortes de prise en charge). Voir « Classement par rubrique » dans references/schema.md.
- Ordre dans chaque section : phase décroissante (IV, III, II/III, II, IIB, IIA/IIB, IIA, I/II, I, OBS, puis 0), puis nombre d'inclus décroissant à phase égale (chiffre officiel, à défaut le secondaire ; les « n.d. » en dernier), puis nom. Le tri est fait par la page : l'ordre des essais dans le fichier de données n'a pas d'importance.
- Par essai : icône de phase à côté du nom, agent, référence(s), statut, inclusions, date des données, date de vérification.
- Inclusions : une barre de progression vers la cible quand la cible est connue ; le nombre d'inclus et la cible sont toujours écrits (`n.d.` si inconnus). Un chiffre secondaire plus récent prolonge la barre en hachuré, avec un astérisque.
- Effectifs par bras sous la barre quand ils sont publics.
- Survol (ou toucher) des inclusions : une bulle avec les commentaires et les sources de chaque chiffre.
- « Montrer plus » / « Masquer » : une ligne avec PIs, sponsors, but, pays d'inclusion, bras et liens.

## Faire une mise à jour

1. **Récupérer les données en cours.** La page publiée contient ses données dans `<script type="application/json" id="essais-data">`. Lire l'artifact (Artifact, action `read`), extraire ce bloc et l'enregistrer en `donnees.json`. C'est le point de départ : on modifie ce qui a changé plutôt que de tout réécrire, pour ne pas perdre les commentaires, bras et liens déjà réunis.
2. **Mettre à jour chaque essai** selon `references/schema.md`. Pour chaque chiffre modifié, mettre à jour `date`, `commentaire` et `sources` en même temps que `n` : la bulle n'a de valeur que si elle explique le chiffre affiché. Mettre `date_verif` à la date du jour sur chaque ligne revérifiée.
3. **Ajouter les nouveaux essais** (y compris ceux annoncés mais pas commencés, en phase `0`) avec un `id` neuf. Ne jamais réutiliser l'`id` d'un autre essai. Renseigner `molecule` (nom du produit, ou liste si l'essai en teste plusieurs) en reprenant la graphie déjà employée pour ce produit, sinon le menu le proposerait deux fois ; un bras ajouté à une plateforme ajoute son produit à la liste.
4. **Traduire ce qui a changé.** Chaque texte modifié ou ajouté doit repartir avec son jumeau `_en` dans la même passe : `objet_en`, `statut_en`, `commentaire_en`, `label_en`… Les nombres, dates, URL et numéros de registre ne sont pas dupliqués, donc rien à traduire de ce côté. Le rendu compare les nombres et les dates des deux langues et s'arrête sur un écart : c'est ce qui garantit que la version anglaise reste une traduction et pas une seconde veille. Dates dans les textes anglais : « 10 Oct 2026 ». Détail des règles dans `references/schema.md`, section « Deux langues ».
5. **Lancer le rendu** : `python scripts/render.py donnees.json page.html`. Corriger toute ERREUR (le rendu s'arrête) et lire les AVERTISSEMENTS (souvent un chiffre sans source, ou un secondaire devenu obsolète).
6. **Publier** `page.html` sur la même URL d'artifact (Artifact, action `publish` avec `url`), sans changer d'icône. Une nouvelle URL casserait les liens déjà partagés.

## Créer la page pour la première fois

Même chose, en partant d'un `donnees.json` écrit selon le schéma, et en publiant sans `url` avec l'icône `chart`. Retenir l'URL obtenue : c'est elle que les mises à jour suivantes reprennent.

## Modifier l'apparence

Pour changer la mise en page ou le comportement, modifier `assets/template.html` (charger d'abord le skill `artifact-design`), garder exactement un `__DATA__` dans le bloc de données, puis relancer le rendu. Les couleurs sont des jetons CSS définis en haut du gabarit, pour le thème clair et le thème sombre.

## Points d'attention

- Ne jamais inventer un chiffre, un numéro de registre ou un nom d'investigateur : `null`, liste vide ou `n.d.`. Un chiffre faux dans un tableau de veille est pire qu'un trou.
- Les URL doivent commencer par `http://` ou `https://` ; les autres ne sont pas affichées comme liens.
- Les textes des données sont affichés comme du texte (jamais interprétés en HTML) : pas besoin d'échapper, et pas de balisage possible.
