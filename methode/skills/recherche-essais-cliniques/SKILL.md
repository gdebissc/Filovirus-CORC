---
name: "recherche-essais-cliniques"
description: Méthode de recherche des données d'essais cliniques et d'études (inclusions, cible, bras, statut, investigateurs, nouveaux essais) pour une veille - connecteur ClinicalTrials.gov, registres, promoteurs, rapports de situation OMS/Africa CDC, presse locale et spécialisée, classement officiel/secondaire selon l'origine du chiffre. À charger avant toute recherche ou mise à jour de décomptes d'inclusions, de statut d'essais ou de nouveaux essais (filovirus, Ebola, Marburg, et toute autre maladie émergente), y compris depuis la tâche planifiée du suivi des essais Filovirus.
---

# Rechercher les données d'essais cliniques

Les décomptes d'inclusions sont rarement là où on les attend. Les registres sont mis à jour tard, les promoteurs publient un communiqué par jalon (100e patient, 200e contact), et le chiffre le plus récent se trouve souvent dans un article de presse locale qui cite un investigateur en conférence de presse, ou dans un rapport de situation de l'OMS. Une recherche qui s'arrête au registre et au site du promoteur rate ces chiffres. Exemple réel : les 857 travailleurs vaccinés dans l'étude BRAVO au 10/10/2026 n'apparaissaient que dans la presse congolaise (actualite.cd), d'après l'investigateur du site de Bunia, et dans un article de CIDRAP.

Le but est donc, pour chaque essai, de trouver **tout chiffre plus récent que celui qu'on a déjà**, d'en remonter l'origine, et de le dater correctement.

## 1. Partir de ce qu'on sait

Pour chaque essai suivi, noter le dernier chiffre connu et sa date. La recherche vise ce qui est postérieur à cette date. Un essai dont rien de neuf n'est trouvé garde son chiffre ; on met seulement à jour sa date de vérification.

## 2. Pour chaque essai, couvrir ces sources

Lancer les recherches en parallèle (plusieurs WebSearch dans le même tour), puis ouvrir avec WebFetch chaque page qui semble donner un chiffre : un extrait de recherche n'est pas une source, et la date ou le contexte y sont souvent faux.

1. **Registre.** Pour ClinicalTrials.gov, utiliser le connecteur dédié (outils `mcp__Clinical_Trials__*`) : `get_trial_details` sur un numéro NCT connu rend le protocole, le schéma, les critères, les sites, les dates et l'effectif inscrit ; `search_trials` (paramètres `condition`, `intervention`, `sponsor`, `status`, `phase`) et `search_by_sponsor` servent à retrouver un essai dont on n'a pas le numéro. Le connecteur remplace la recherche web sur ce registre, qui s'affichait vide avec WebFetch. Deux précautions : l'effectif du registre est une donnée de registre, souvent en retard de plusieurs semaines sur la réalité du recrutement et parfois encore à l'état de cible (distinguer l'effectif constaté de l'effectif prévu) ; et **tous les essais ne sont pas sur ClinicalTrials.gov** — les essais enregistrés sur ISRCTN, PACTR, CTIS ou auprès d'un promoteur africain n'y figurent pas, donc une absence de résultat ne prouve rien. Pour ISRCTN, ouvrir la version PDF `https://www.isrctn.com/pdf/ISRCTN…` (la page HTML s'affiche vide). PACTR : chercher le numéro.
2. **Promoteur et site de l'essai** : page d'actualités du site de l'essai, du promoteur et des partenaires (ONG, instituts). Les jalons y sont annoncés.
3. **Rapports officiels de situation** : Disease Outbreak News de l'OMS, rapports de situation OMS AFRO (souvent en PDF sur iris.who.int), points presse de l'Africa CDC, rapports du ministère ou de l'institut national de santé publique, ECDC, comptes rendus de réunions scientifiques (ex. ANRS MIE). Ils donnent des chiffres de contre-mesures (doses, contacts sous PEP, patients traités).
4. **Presse spécialisée** : CIDRAP, STAT, Science, The Lancet Infectious Diseases (news), BioWorld, Health Policy Watch, Devex, Fierce, Endpoints.
5. **Agences et presse générale** : AP, Reuters, AFP, Anadolu ; un même article d'agence est republié par plusieurs sites (si une page refuse WebFetch, chercher le même titre sur un autre site, par ex. AP sur PBS au lieu d'ABC).
6. **Presse locale, dans la langue du pays** : c'est là que les investigateurs donnent leurs chiffres en conférence de presse. Pour la RDC : actualite.cd, Radio Okapi, 7sur7.cd, mediacongo, Agence congolaise de presse ; Ouganda : Monitor, New Vision ; Kenya : The EastAfrican, Standard ; panafricain : Africanews, APA news.
7. **Trackers et analyses** (secondaires, mais utiles pour savoir qu'un chiffre existe) : IPPS (ippsecretariat.org), trackers indépendants, Substack d'analystes, Wikipédia (seulement pour ses références). Toujours remonter à la source qu'ils citent.
8. **Financeurs de la recherche** : portefeuilles et appels d'urgence des bailleurs (Global Health EDCTP3 et CORDIS pour les fonds européens, CEPI, Wellcome, ANRS MIE, NIH RePORTER), et salles de presse des instituts de recherche (Institut Pasteur, IRD, ITM Anvers, INRB, MRC/UVRI). Une étude financée en urgence y apparaît des semaines avant d'avoir un registre, un site ou un article de presse, et certaines n'en auront jamais.

## 3. Formuler les requêtes

- Le nom de l'essai **et** son produit ou son objet, plus un mot de décompte : « BRAVO Ervebo vaccinated », « EBO-PEP obeldesivir participants enrolled ».
- **En français et en anglais** (et dans la langue locale quand c'est pertinent) : « BRAVO travailleurs de première ligne vaccinés », « essai EBO-PEP inclus contacts ».
- Le **nom de l'investigateur** ou du porte-parole, qui donne les chiffres en conférence de presse.
- Le mois et l'année en cours, ou « today », pour remonter les articles récents.
- Les mots du décompte varient : enrolled, randomized, recruited, vaccinated, dosed, participants, patients, contacts ; inclus, recrutés, vaccinés, traités.
- Si une requête ne donne rien, la reformuler sous un autre angle plutôt que la répéter : autre langue, autre source (site du promoteur, presse locale), autre mot.

## 4. Classer chaque chiffre selon son origine

Le classement dépend de **qui est à l'origine du chiffre**, pas du site qui le publie.

- **Officiel (primaire)** : chiffre donné par le promoteur, un investigateur nommé, l'OMS, l'Africa CDC, le ministère, le CEPI ou le registre, **même relayé par la presse**, à condition que l'article l'attribue clairement. Le commentaire dit qui l'a déclaré et où : « Déclaré par le Dr X, investigateur du site de Bunia, en conférence de presse (actualite.cd, 10/10/2026). »
- **Secondaire** : chiffre non attribué, ou estimé par un tiers (journaliste, tracker, analyse indépendante), ou total agrégé dont la ventilation n'est pas donnée.
- Quand une source secondaire cite une source primaire, ouvrir la source primaire et citer celle-ci. Si elle est introuvable, garder le chiffre en secondaire en nommant la source citée.

## 5. Dater et vérifier

- La date du chiffre est celle à laquelle il se rapporte (« au 14/09 »), sinon celle de la déclaration, sinon celle de publication. Si la page n'est pas datée, déduire la date de ses liens ou de son contenu et le dire dans le commentaire (« article non daté, vers mi-octobre d'après ses sources »).
- Vérifier que le chiffre compte bien ce qu'on croit : inclus ou seulement vaccinés, un bras ou tout l'essai, un site ou tous, l'essai ou tous les essais d'un pays (l'Africa CDC donne parfois un total pour tous les essais thérapeutiques).
- Se méfier des homonymes : un acronyme d'essai peut désigner une autre étude (MBOTE mpox et MBOTE-BDBV ; Tumaini est aussi un jeu de prévention du VIH).
- Un chiffre plus ancien que celui qu'on a ne remplace rien.
- Ne jamais déduire un chiffre absent : pas d'estimation, pas d'arrondi, pas de calcul non signalé comme tel.

## 6. Chercher les nouveaux essais

À chaque passage, chercher aussi ce qui n'est pas encore suivi. Le périmètre n'est pas seulement l'essai d'un vaccin ou d'un médicament enregistré : il comprend les études observationnelles, de sérologie, de diagnostic et de surveillance menées sur l'agent, qui n'ont souvent ni numéro de registre ni produit, et que les requêtes centrées sur un produit ou un registre ne trouvent pas. Exemple réel : PREP TBOX Plus 2 et EPoCA-BVD, deux extensions Bundibugyo de projets européens (surveillance et diagnostic au point de soins), financées en urgence par Global Health EDCTP3 en juillet 2026, ont manqué au suivi pendant quatre mois : pas de registre, pas de communiqué sous ces noms, seulement les pages du financeur sous le nom du projet initial (Ebola PREP-TBOX, EPoCA).

Le balayage tient en quatre angles, chacun rattrapant ce que les autres ratent :

- **Registres.** Sur ClinicalTrials.gov, le connecteur fait ce balayage en quelques appels : `search_trials` avec `condition` sur chaque agent (« Bundibugyo », « Ebola », « Marburg », « Sudan virus »), sans filtre de statut pour attraper aussi les `NOT_YET_RECRUITING`, puis `search_by_sponsor` sur les promoteurs connus (IAVI, Moderna, University of Oxford, Public Health Vaccines, Sabin Vaccine Institute, INRB, ANRS MIE) pour voir arriver un essai avant son annonce publique. ISRCTN et PACTR par recherche web sur l'agent.
- **Annonces de contre-mesures** : CEPI, OMS (R&D Blueprint, groupes consultatifs techniques), Africa CDC, sites des promoteurs connus, presse spécialisée.
- **Financeurs** : appels d'urgence et projets financés sur l'agent (Global Health EDCTP3, CORDIS, CEPI, Wellcome, ANRS MIE) ; chercher l'agent (« Bundibugyo ») plutôt qu'un nom d'étude, puis suivre chaque projet par son nom initial, son numéro de subvention et son consortium.
- **Instituts de recherche** : salles de presse de l'Institut Pasteur, de l'IRD, de l'ITM Anvers, de l'INRB, du MRC/UVRI, et comptes rendus de coordination (ANRS MIE, CORC filovirus) : c'est là qu'apparaissent les études de sérologie, de cohorte et de diagnostic.

Ce qui entre dans le suivi : les études qui incluent des personnes ou analysent leurs prélèvements — essais, cohortes, enquêtes de sérologie, évaluations de tests diagnostiques sur échantillons de patients, surveillance active avec prélèvements. Les projets de modélisation, de sciences sociales ou de coordination, et les simples évaluations de laboratoire sans protocole d'étude, n'y entrent pas : les citer en une ligne dans le résumé de fin de tâche, pour que l'utilisateur décide. Une étude trouvée entre dans le suivi dès qu'elle est annoncée publiquement, même sans chiffre : stade 0 tant qu'aucun participant n'est inclus, ou OBS si elle est observationnelle et a démarré. Un nom qui n'apparaît que dans une liste « à surveiller » n'est pas suivi : dès qu'une source publique le décrit, l'ajouter comme ligne plutôt que de le laisser en note. Quand le nom usuel d'une étude ne se trouve pas en ligne (extension financée sous le nom du projet initial), garder ce nom et donner le projet initial et le numéro de subvention en référence.

## 7. Savoir s'arrêter et rendre compte

Un essai est vérifié quand on a regardé au moins : son registre, le site du promoteur ou de l'essai, un rapport officiel récent, et une recherche de presse en français et en anglais. Pour chaque essai, garder une trace de ce qui a changé : ancien chiffre → nouveau chiffre, date, source, classement. Cette trace sert au résumé de fin de tâche.

Le fichier `references/filovirus.md` donne, pour les essais Filovirus suivis, les sources, les mots-clés et les investigateurs à chercher. Le lire avant une mise à jour de ce suivi. Quand une nouvelle source utile apparaît, la signaler dans le résumé de fin de tâche pour qu'elle y soit ajoutée.
