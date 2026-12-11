#!/usr/bin/env python3
"""Publie le suivi de la recherche sur les filovirus dans ce dépôt (GitHub Pages).

Écrit, à partir de la page rendue par le skill rendu-essais-filovirus :
  suivi-filovirus/index.html    la page, telle que publiée sur claude.ai
  suivi-filovirus/donnees.json  ses données (bloc essais-data), lisibles par machine
et exporte la méthode qui a produit la veille :
  methode/skills/<nom>/...      les skills utilisés (copie intégrale du dossier)
  methode/prompts/<nom>.md      le prompt de la tâche planifiée, adresses e-mail masquées

Le dépôt est public : le script masque toute adresse e-mail dans le prompt, refuse
d'écrire si une adresse subsiste dans un fichier exporté, et ignore les fichiers
cachés des dossiers de skills.

Usage :
  python3 outils/publier_suivi.py --page page.html \
      --skills-root /chemin/vers/skills [--skills-root autre/chemin] \
      [--prompt prompt.txt] [--date AAAA-MM-JJ]
Le commit et le push restent à la charge de l'appelant.
"""
import argparse
import datetime as dt
import json
import pathlib
import re
import shutil
import sys

DEPOT = pathlib.Path(__file__).resolve().parent.parent
SKILLS = ("recherche-essais-cliniques", "rendu-essais-filovirus")
NOM_PROMPT = "suivi-essais-filovirus"
COURRIEL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
BLOC = re.compile(r'<script type="application/json" id="essais-data">(.*?)</script>', re.S)
AUTORISES = {"git@github.com"}  # adresses techniques sans caractère personnel


def trouver_skill(nom, racines):
    for racine in racines:
        for skill_md in sorted(pathlib.Path(racine).expanduser().rglob("SKILL.md")):
            if skill_md.parent.name == nom:
                return skill_md.parent
    return None


def adresses(texte):
    return [a for a in COURRIEL.findall(texte) if a not in AUTORISES]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--page", required=True, help="page.html rendue par render.py")
    ap.add_argument("--skills-root", action="append", default=[], help="dossier où chercher les skills (répétable)")
    ap.add_argument("--prompt", help="fichier texte contenant le prompt de la tâche planifiée")
    ap.add_argument("--date", default=dt.date.today().isoformat())
    a = ap.parse_args()

    page = pathlib.Path(a.page).read_text(encoding="utf-8")
    m = BLOC.search(page)
    if not m:
        sys.exit("ERREUR : bloc essais-data absent de la page.")
    donnees = json.loads(m.group(1).replace("<\\/", "</"))
    for cle in ("panel-projets", "chips-recr"):
        if cle not in page:
            sys.exit(f"ERREUR : « {cle} » absent de la page (mauvais gabarit ?).")

    sortie = DEPOT / "suivi-filovirus"
    sortie.mkdir(exist_ok=True)
    (sortie / "index.html").write_text(page, encoding="utf-8")
    (sortie / "donnees.json").write_text(json.dumps(donnees, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"Page : {len(donnees.get('essais', []))} essais, {len(donnees.get('projets', []))} projets")

    manquants = []
    if a.skills_root:
        for nom in SKILLS:
            src = trouver_skill(nom, a.skills_root)
            if src is None:
                manquants.append(nom)
                continue
            dest = DEPOT / "methode" / "skills" / nom
            if dest.exists():
                shutil.rmtree(dest)
            shutil.copytree(src, dest, ignore=shutil.ignore_patterns(".*", "__pycache__"))
            print(f"Skill exporté : {nom} ({src})")
    if manquants:
        print("AVERTISSEMENT : skills introuvables, copie précédente conservée : " + ", ".join(manquants))

    if a.prompt:
        texte = pathlib.Path(a.prompt).read_text(encoding="utf-8").strip()
        texte = COURRIEL.sub("<adresse masquée>", texte)
        dest = DEPOT / "methode" / "prompts" / f"{NOM_PROMPT}.md"
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(
            f"# Prompt de la tâche planifiée « Suivi essais cliniques Filovirus »\n\n"
            f"Exporté le {a.date}. Exécution hebdomadaire (dimanche, Europe/Paris) par Claude. "
            f"Les adresses e-mail sont masquées.\n\n````text\n{texte}\n````\n",
            encoding="utf-8",
        )
        print(f"Prompt exporté : {dest.relative_to(DEPOT)}")

    fautes = []
    for f in list((DEPOT / "methode").rglob("*")) + [sortie / "index.html", sortie / "donnees.json"]:
        if f.is_file():
            try:
                trouve = adresses(f.read_text(encoding="utf-8"))
            except UnicodeDecodeError:
                continue
            if trouve:
                fautes.append(f"{f.relative_to(DEPOT)} : {', '.join(sorted(set(trouve)))}")
    if fautes:
        sys.exit("ERREUR : adresse e-mail dans un fichier publié, ne pas pousser :\n  " + "\n  ".join(fautes))

    (sortie / "derniere-mise-a-jour.txt").write_text(a.date + "\n", encoding="utf-8")
    print("OK")


if __name__ == "__main__":
    main()
