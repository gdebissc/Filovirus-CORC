# Schéma des données

Un fichier JSON : `{"essais": [ ... ]}`. Une entrée par étude. Les textes sont rédigés en français, puis traduits : voir « Deux langues, une seule source de données ».
Dates au format `JJ/MM/AAAA`. Un nombre inconnu vaut `null` (jamais 0, jamais une estimation).

## Champs d'un essai

| Champ | Type | Contenu |
| --- | --- | --- |
| `id` | texte | Identifiant stable, minuscules, chiffres, tirets (`ebo-pep`). Ne change jamais d'une semaine à l'autre. |
| `categorie` | texte | `Vaccins`, `Traitements et PEP` ou `Études observationnelles`. Voir « Classement par rubrique » ci-dessous : une étude observationnelle de vaccin va dans `Vaccins`. |
| `etude` | texte | Nom court de l'étude (`PARTNERS`, `mRNA-1469 (Moderna)`). |
| `phase` | texte | `0`, `I`, `I/II`, `II`, `IIA`, `IIB`, `IIA/IIB`, `II/III`, `III`, `IV` ou `OBS`. Voir « Phase » ci-dessous. |
| `agent` | texte | Code du virus : `BDBV`, `EBOV`, `SUDV`, `MARV`, ou `Filovirus` si plusieurs. |
| `objet` | texte | Produit ou objet en une ligne (`MBP134, remdésivir, combinaison vs soins standard`). |
| `molecule` | texte ou liste | Produit(s) étudié(s), qui alimentent le menu « Molécule » : un nom (`"NV-387"`), ou une liste quand l'essai en teste plusieurs, bras annoncés compris (`["MBP134", "Remdésivir", "Maftivimab"]`). Absent pour une étude sans produit : elle sort sous « Sans produit à l'étude ». Écrire un même produit exactement pareil d'un essai à l'autre (le rendu signale deux graphies proches). |
| `statut` | texte | Statut court (`En cours depuis le 02/07/2026`, `Recrutement terminé`, `Annoncé, non commencé`). |
| `reference` | liste de `{label, url}` | Numéros de registre (NCT, ISRCTN, PACTR, IRAS, ANRS…). Liste vide si aucun. |
| `sponsors` | texte | Promoteur(s), puis financeurs après un tiret. |
| `pis` | liste de textes | Investigateurs principaux, avec l'institution entre parenthèses. |
| `but` | texte | But de l'étude en une ou deux phrases. |
| `pays` | liste de textes | Pays d'inclusion, avec la région ou la ville entre parenthèses si connue. |
| `bras` | liste de bras | Bras, cohortes ou groupes (voir ci-dessous). Liste vide si un seul groupe. |
| `inclusions` | chiffre | Dernier nombre d'inclus issu d'une source **officielle ou primaire**. |
| `cible` | chiffre | Effectif cible. `{"n": null}` si inconnu. |
| `secondaire` | chiffre ou `null` | Chiffre d'inclus **plus récent** que `inclusions`, publié seulement par une source secondaire. |
| `liens` | liste de `{label, url}` | Pages utiles : registre, site de l'essai, protocole, communiqués. |
| `date_verif` | date | Date à laquelle la ligne a été revérifiée. |

## Deux langues, une seule source de données

La page a une bascule FR/EN. Le français est la langue de rédaction, l'anglais la traduction : la veille, les sources et la tâche hebdomadaire sont en français, et une seule langue de travail évite que les deux versions se mettent à raconter des choses différentes.

La garantie que les deux versions disent la même chose est structurelle, pas déclarative : **un chiffre, une date, une URL, un numéro de registre, une phase ou une catégorie ne sont stockés qu'une fois** et sont affichés tels quels dans les deux langues. Seuls les textes libres ont un jumeau suffixé `_en` :

| Champ | Jumeau |
| --- | --- |
| `etude` (quand le nom contient un mot français : « cAd3-Marburg (États-Unis) ») | `etude_en` |
| `objet`, `statut`, `sponsors`, `but` | `objet_en`, `statut_en`, `sponsors_en`, `but_en` |
| `pays`, `pis` (listes, même longueur, même ordre) | `pays_en`, `pis_en` |
| `commentaire` et `texte` d'un chiffre | `commentaire_en`, `texte_en` |
| `nom` et `note` d'un bras | `nom_en`, `note_en` |
| `molecule` (nom ou liste, même ordre), seulement si le nom change en anglais (`Remdésivir` → `Remdesivir`) | `molecule_en` |
| `label` d'une source, d'une référence ou d'un lien | `label_en` |

Aucun autre champ n'accepte de jumeau : `render.py` refuse `n_en`, `date_en`, `url_en`, `phase_en`, `categorie_en` et consorts, qui ouvriraient la porte à deux valeurs divergentes.

Règles d'écriture :

- **Jumeau manquant** : la vue anglaise affiche le texte français. On perd la traduction, jamais l'information ; le rendu le signale en avertissement. Un identifiant de registre (`NCT07842107`, `ANRS 0515s`) et un nom de personne sans mention de rôle n'ont pas besoin de jumeau, ils s'écrivent pareil dans les deux langues.
- **Mêmes chiffres, mêmes dates des deux côtés.** Le rendu compare les nombres et les dates du français et de l'anglais, séparateurs de milliers neutralisés (`3 620` = `3,620`) : un écart est une ERREUR qui arrête le rendu. C'est ce contrôle qui empêche une traduction d'introduire un chiffre que le français ne dit pas, ou d'en perdre un.
- **Dates dans les textes anglais** : les écrire « 10 Oct 2026 » (jamais 10/10/2026), comme les colonnes de la page en vue anglaise, pour qu'un lecteur anglophone ne lise pas le jour comme un mois. Le contrôle de parité comprend les deux formats, millésime omis compris (« le 23/10 » ↔ « on 23 Oct »).
- **Traduire, pas réécrire** : même périmètre, même attribution, mêmes réserves. Si le commentaire français dit qui a déclaré le chiffre et ce qu'il compte exactement, l'anglais le dit aussi.
- `n.d.` devient `n.a.` dans la vue anglaise : c'est un libellé de la page, pas une donnée, il n'y a rien à traduire dans le fichier.

## Un chiffre (`inclusions`, `cible`, `secondaire`)

```json
{"n": 204, "texte": null, "date": "14/09/2026",
 "commentaire": "Sous-protocole obeldésivir seulement ; la cohorte remdésivir est comptée à part.",
 "sources": [{"label": "EBO-PEP, jalon des 200 inclusions", "url": "https://ebo-pep.com/..."}]}
```

- `n` : nombre, ou `null`. Sert à la barre de progression.
- `texte` : affichage libre quand le nombre seul trompe (`"≥ 100"`, `"> 1 000"`, `"≈ 3 620"`). Si présent, il remplace `n` à l'affichage ; garder `n` rempli avec la valeur basse pour la barre.
- `date` : date à laquelle le chiffre se rapporte (pas la date de consultation).
- `commentaire` : ce que le lecteur doit savoir (périmètre, source indirecte, écart entre sources). Apparaît dans la bulle. Sa traduction va dans `commentaire_en`.
- `sources` : pages d'où vient le chiffre. Apparaissent dans la bulle, cliquables.

## Un bras

```json
{"nom": "Remdésivir, enfants < 12 ans et femmes enceintes ou allaitantes", "n": 60, "date": "04/09/2026",
 "note": "Cohorte interventionnelle non randomisée.", "sources": [{"label": "...", "url": "..."}]}
```

`n` (et `texte`, `cible`) seulement si le nombre par bras est public. Un bras sans nombre garde `n: null` : il apparaît dans la ligne détaillée, pas sous la barre. Les bras qui ont `date` ou `note` ont aussi leur bloc dans la bulle.

## Phase

- Essai interventionnel : la phase du registre. Une plateforme phase 2/3 → `II/III`. Une phase II en deux parties dont seule la IIA a commencé → `IIA`.
- Essai annoncé publiquement mais sans premier participant inclus → `0`, quelle que soit la phase prévue (la mentionner dans `statut` : `Phase 1 annoncée, non commencée`). Il passe à sa vraie phase dès le premier inclus.
- Étude observationnelle → `OBS`.

## Classement par rubrique

La rubrique dit **sur quoi porte l'étude**, la phase dit **comment elle est faite**. Les deux sont indépendantes.

- `Vaccins` : tous les essais vaccinaux interventionnels **et** les études observationnelles dont l'objet est un vaccin — efficacité en vie réelle (BRAVO), protection croisée ou sérologie après vaccination (AREBO-BUDSEV). Ces dernières gardent `"phase": "OBS"` : l'icône OBS, arrondie, les distingue des essais interventionnels dans la liste.
- `Traitements et PEP` : traitements curatifs et prophylaxie post-exposition (PARTNERS, EBO-PEP, NV-387).
- `Études observationnelles` : seulement les études sans produit à l'étude — histoire naturelle, cinétique virale, cohortes de prise en charge (MBOTE-BDBV, TEMBO), sérologie (TAMBUA), et projets de diagnostic ou de surveillance (EPoCA-BVD, PREP TBOX Plus 2). Ces derniers, souvent financés comme projets de recherche sans registre, restent en phase `0` tant que leur démarrage sur le terrain n'est pas documenté ; leur référence est alors le numéro de subvention, avec le projet initial s'il s'agit d'une extension.

Une étude qui évalue un vaccin déjà commercialisé, sans randomisation, reste donc dans `Vaccins`. En cas de doute, trancher sur la question à laquelle l'étude répond : « ce vaccin protège-t-il ? » → `Vaccins` ; « comment évolue la maladie ou sa prise en charge ? » → `Études observationnelles`.

## Règle officielle / secondaire

Le classement dépend de l'origine du chiffre, pas du site qui le publie. `inclusions` prend les chiffres officiels ou primaires : registre, promoteur, investigateur nommé, OMS, CEPI, ANRS MIE, MSF, Africa CDC, ministère, même relayés par la presse quand l'article les attribue clairement (le commentaire dit alors qui l'a déclaré). Un chiffre non attribué, estimé par un tiers ou agrégé sans ventilation va dans `secondaire`, affiché hachuré et marqué d'un astérisque. La méthode de recherche complète est dans le skill `recherche-essais-cliniques`. Quand le promoteur publie un chiffre égal ou supérieur, `secondaire` repasse à `null`.
