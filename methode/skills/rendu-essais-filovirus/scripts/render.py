#!/usr/bin/env python3
"""Rend l'application web du suivi des essais Filovirus.

Usage :
    python render.py donnees.json sortie.html [--template chemin/template.html]

Lit le fichier de données (schéma : references/schema.md), le vérifie, puis
l'insère dans le gabarit HTML. Le résultat est une page autonome, prête à être
publiée telle quelle comme artifact.

Code de sortie 1 si les données ont une erreur bloquante ; les avertissements
sont affichés mais n'empêchent pas le rendu.
"""
import argparse
import json
import re
import sys
from pathlib import Path

CATEGORIES = {"Vaccins", "Traitements et PEP", "Études observationnelles"}
PHASES = {"0", "I", "I/II", "II", "IIA", "IIB", "IIA/IIB", "II/III", "III", "IV", "OBS"}
DATE_RE = re.compile(r"^\d{2}/\d{2}/\d{4}$")
DEFAULT_TEMPLATE = Path(__file__).resolve().parent.parent / "assets" / "template.html"


# --- Parité français / anglais -------------------------------------------------
# Une seule source de données nourrit les deux langues : les nombres, les dates, les
# URL, la phase et la catégorie ne sont stockés qu'une fois. Seuls les textes libres
# ont un jumeau « _en ». Ces contrôles garantissent qu'une traduction n'introduit pas
# une information différente : mêmes dates, mêmes nombres de part et d'autre, et aucun
# jumeau « _en » sur un champ structurant.
TRADUISIBLES = {"etude", "objet", "statut", "sponsors", "but", "pays", "pis",
                "commentaire", "texte", "nom", "note", "label", "molecule"}
MOIS_EN = {m: i + 1 for i, m in enumerate(
    ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"])}
DATE_FR_RE = re.compile(r"\b(\d{2})/(\d{2})/(\d{4})\b")
DATE_EN_RE = re.compile(r"\b(\d{1,2})\s+([A-Za-z]{3})[a-z]*\.?\s+(\d{4})\b")
# Dates sans millésime : « le 23/10 » en français, « on 23 Oct » en anglais.
DATE_FR_COURTE_RE = re.compile(r"\b(\d{1,2})/(\d{1,2})\b")
DATE_EN_COURTE_RE = re.compile(r"\b(\d{1,2})\s+([A-Za-z]{3})[a-z]*\.?(?!\s+\d{4})\b")
NOMBRE_RE = re.compile(r"\d[\d\s.,\u202f\u00a0]*\d|\d")


def _dates(texte):
    """Dates du texte, quel que soit son format (14/09/2026 ou 14 Sep 2026)."""
    found = set()
    reste = texte
    for m in DATE_FR_RE.finditer(texte):
        found.add((int(m.group(1)), int(m.group(2)), int(m.group(3))))
    reste = DATE_FR_RE.sub(" ", reste)
    for m in DATE_EN_RE.finditer(reste):
        mois = MOIS_EN.get(m.group(2).lower())
        if mois:
            found.add((int(m.group(1)), mois, int(m.group(3))))
    reste = DATE_EN_RE.sub(" ", reste)
    for m in DATE_FR_COURTE_RE.finditer(reste):
        found.add((int(m.group(1)), int(m.group(2)), None))
    reste = DATE_FR_COURTE_RE.sub(" ", reste)
    for m in DATE_EN_COURTE_RE.finditer(reste):
        mois = MOIS_EN.get(m.group(2).lower())
        if mois:
            found.add((int(m.group(1)), mois, None))
            reste = reste.replace(m.group(0), " ")
    return found, reste


def _nombres(texte):
    """Nombres du texte, séparateurs de milliers neutralisés (3 620 == 3,620)."""
    out = []
    for m in NOMBRE_RE.finditer(texte):
        chiffres = re.sub(r"[^\d]", "", m.group(0))
        if chiffres:
            out.append(chiffres.lstrip("0") or "0")
    return sorted(out)


def check_traduction(where, fr, en, errors):
    """Le jumeau anglais doit porter les mêmes dates et les mêmes nombres que le français."""
    if not isinstance(en, str) or not en.strip():
        return
    if not isinstance(fr, str):
        errors.append(f"{where}_en : traduction sans texte français correspondant")
        return
    d_fr, reste_fr = _dates(fr)
    d_en, reste_en = _dates(en)
    if d_fr != d_en:
        fmt_d = lambda s: ", ".join(f"{j:02d}/{m:02d}" + (f"/{a}" if a else "") for j, m, a in sorted(s, key=lambda x: (x[2] or 0, x[1], x[0]))) or "aucune"
        manque, ajout = fmt_d(d_fr - d_en), fmt_d(d_en - d_fr)
        errors.append(f"{where}_en : dates différentes du français (absentes de l'anglais : {manque} ; en trop : {ajout})")
    n_fr, n_en = _nombres(reste_fr), _nombres(reste_en)
    if n_fr != n_en:
        errors.append(f"{where}_en : nombres différents du français ({n_fr} contre {n_en})")


def besoin_traduction(base, s):
    """Un identifiant de registre (« NCT07842107 », « ANRS 0515s ») et un nom de personne
    sans mention de rôle s'écrivent pareil dans les deux langues : ne pas les réclamer."""
    if not isinstance(s, str) or not s.strip():
        return False
    if base == "pis":
        dedans = re.findall(r"\(([^)]*)\)", s)
        return any(re.search(r"[a-zà-ÿ]{3,}", p) for p in dedans)
    if base == "label":
        reste = re.sub(r"\b[A-ZÀ-Ý0-9][A-ZÀ-Ý0-9\-/]*\b", " ", s)
        reste = re.sub(r"[\d\W_]+", " ", reste)
        return any(len(mot) >= 3 for mot in reste.split())
    return True


def check_champs_en(where, obj, errors, warnings, attendus=()):
    """Jumeaux « _en » : seulement sur les textes libres, et seulement s'ils traduisent
    quelque chose. Un texte français sans jumeau n'est qu'un avertissement : la page
    affiche alors le français en vue anglaise, ce qui perd la traduction mais jamais
    l'information."""
    if not isinstance(obj, dict):
        return
    for cle in obj:
        if not cle.endswith("_en"):
            continue
        base = cle[:-3]
        if base not in TRADUISIBLES:
            errors.append(f"{where}.{cle} : champ non traduisible ; nombres, dates, URL, phase et catégorie ne sont stockés qu'une fois")
            continue
        val, ref = obj[cle], obj.get(base)
        if isinstance(val, list):
            if not isinstance(ref, list) or len(val) != len(ref):
                errors.append(f"{where}.{cle} : la liste traduite n'a pas le même nombre d'entrées que {base}")
            else:
                for i, (a, b) in enumerate(zip(ref, val)):
                    check_traduction(f"{where}.{base}[{i}]", a, b, errors)
        else:
            check_traduction(f"{where}.{base}", ref, val, errors)
    for base in attendus:
        val = obj.get(base)
        if obj.get(base + "_en"):
            continue
        manque = (besoin_traduction(base, val) if isinstance(val, str)
                  else isinstance(val, list) and any(besoin_traduction(base, x) for x in val))
        if manque:
            warnings.append(f"{where}.{base} : pas de traduction anglaise ({base}_en), le français sera affiché en vue anglaise")


def check_links(where, items, errors, warnings):
    """Liste de {label, url}. Une URL non http(s) n'arrête pas le rendu : la page
    l'affiche comme simple texte, on prévient seulement."""
    if items is None:
        return
    if not isinstance(items, list):
        errors.append(f"{where} doit être une liste")
        return
    for i, s in enumerate(items):
        if not isinstance(s, dict) or not s.get("label"):
            errors.append(f"{where}[{i}] doit avoir un champ label")
        elif s.get("url") and not re.match(r"^https?://", s["url"]):
            warnings.append(f"{where}[{i}] : URL ignorée (doit commencer par http(s)://), le libellé sera affiché sans lien")


def check_figure(where, fig, errors, warnings, required=True):
    if fig is None:
        if required:
            errors.append(f"{where} manquant (mettre {{\"n\": null}} si inconnu)")
        return
    if not isinstance(fig, dict):
        errors.append(f"{where} doit être un objet")
        return
    n = fig.get("n")
    if n is not None and (not isinstance(n, (int, float)) or isinstance(n, bool) or n < 0):
        errors.append(f"{where}.n doit être un nombre positif ou null (reçu {n!r})")
    d = fig.get("date")
    if d and d != "n.d." and not DATE_RE.match(d):
        errors.append(f"{where}.date doit être au format JJ/MM/AAAA (reçu {d!r})")
    check_links(f"{where}.sources", fig.get("sources"), errors, warnings)
    check_champs_en(where, fig, errors, warnings, attendus=("commentaire",))
    for i, s in enumerate(fig.get("sources") or []):
        check_champs_en(f"{where}.sources[{i}]", s, errors, warnings, attendus=("label",))
    if n is not None and not fig.get("sources"):
        warnings.append(f"{where} : chiffre {n} sans source")


def check_molecule(where, t, errors, warnings):
    """molecule : le ou les produits étudiés, qui alimentent le menu de filtre. Un nom
    seul ou une liste de noms ; absent (ou liste vide) pour une étude sans produit.
    Le même produit doit s'écrire pareil d'un essai à l'autre, sinon le menu le
    proposerait deux fois."""
    m = t.get("molecule")
    if m is None:
        if t.get("categorie") != "Études observationnelles":
            warnings.append(f"{where} : molecule absente ; l'essai ne sortira que sous « Sans produit à l'étude » dans le menu des molécules")
        return
    noms = m if isinstance(m, list) else [m]
    if not all(isinstance(x, str) and x.strip() for x in noms):
        errors.append(f"{where}.molecule : un nom ou une liste de noms non vides")


def check_molecules_coherentes(trials, warnings):
    """Signale deux graphies proches d'un même produit (« Remdesivir » / « Remdésivir »)."""
    import unicodedata
    def cle(x):
        x = unicodedata.normalize("NFKD", x).encode("ascii", "ignore").decode().lower()
        return re.sub(r"[^a-z0-9]", "", x)
    vus = {}
    for t in trials:
        if not isinstance(t, dict):
            continue
        m = t.get("molecule")
        for nom in (m if isinstance(m, list) else [m] if m else []):
            if isinstance(nom, str):
                vus.setdefault(cle(nom), set()).add(nom)
    for graphies in vus.values():
        if len(graphies) > 1:
            warnings.append(f"molécule écrite de plusieurs façons : {sorted(graphies)} ; le menu les proposera séparément")


def validate(data):
    errors, warnings = [], []
    trials = data.get("essais") if isinstance(data, dict) else data
    if not isinstance(trials, list) or not trials:
        return ["le fichier doit contenir une liste « essais » non vide"], warnings
    seen = set()
    check_molecules_coherentes(trials, warnings)
    for i, t in enumerate(trials):
        w = f"essais[{i}]"
        if not isinstance(t, dict):
            errors.append(f"{w} doit être un objet")
            continue
        tid = t.get("id")
        w = f"essai « {tid or i} »"
        if not tid or not re.match(r"^[a-z0-9-]+$", str(tid)):
            errors.append(f"{w} : id manquant ou invalide (minuscules, chiffres, tirets)")
        elif tid in seen:
            errors.append(f"{w} : id en double")
        seen.add(tid)
        for key in ("etude", "categorie", "phase", "statut"):
            if not t.get(key):
                errors.append(f"{w} : champ {key} manquant")
        if t.get("categorie") and t["categorie"] not in CATEGORIES:
            errors.append(f"{w} : categorie inconnue {t['categorie']!r} (attendu : {sorted(CATEGORIES)})")
        if t.get("phase") and str(t["phase"]).upper() not in PHASES:
            errors.append(f"{w} : phase inconnue {t['phase']!r} (attendu : {sorted(PHASES)})")
        if t.get("categorie") == "Études observationnelles" and str(t.get("phase", "")).upper() not in ("OBS", "0"):
            warnings.append(f"{w} : étude observationnelle avec une phase {t.get('phase')!r} (attendu OBS ou 0)")
        check_figure(f"{w}.inclusions", t.get("inclusions"), errors, warnings)
        check_figure(f"{w}.cible", t.get("cible"), errors, warnings)
        check_figure(f"{w}.secondaire", t.get("secondaire"), errors, warnings, required=False)
        sec, inc = t.get("secondaire"), t.get("inclusions") or {}
        if sec and sec.get("n") is not None and inc.get("n") is not None and sec["n"] <= inc["n"]:
            warnings.append(f"{w} : le chiffre secondaire ({sec['n']}) n'est pas plus récent que l'officiel ({inc['n']}) ; le retirer")
        for j, b in enumerate(t.get("bras") or []):
            if not isinstance(b, dict) or not b.get("nom"):
                errors.append(f"{w}.bras[{j}] doit avoir un nom")
            else:
                check_figure(f"{w}.bras[{j}]", b, errors, warnings, required=False)
        for key in ("reference", "liens"):
            check_links(f"{w}.{key}", t.get(key), errors, warnings)
        check_molecule(w, t, errors, warnings)
        check_champs_en(w, t, errors, warnings,
                        attendus=("objet", "statut", "sponsors", "but", "pays", "pis"))
        for j, b in enumerate(t.get("bras") or []):
            check_champs_en(f"{w}.bras[{j}]", b, errors, warnings, attendus=("nom",))
        for key in ("reference", "liens"):
            for j, s in enumerate(t.get(key) or []):
                check_champs_en(f"{w}.{key}[{j}]", s, errors, warnings, attendus=("label",))
        dv = t.get("date_verif")
        if not dv or not DATE_RE.match(dv):
            errors.append(f"{w} : date_verif manquante ou pas au format JJ/MM/AAAA")
    return errors, warnings


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("donnees")
    ap.add_argument("sortie")
    ap.add_argument("--template", default=str(DEFAULT_TEMPLATE))
    args = ap.parse_args()

    data = json.loads(Path(args.donnees).read_text(encoding="utf-8"))
    errors, warnings = validate(data)
    for w in warnings:
        print(f"AVERTISSEMENT : {w}", file=sys.stderr)
    if errors:
        for e in errors:
            print(f"ERREUR : {e}", file=sys.stderr)
        sys.exit(1)

    template = Path(args.template).read_text(encoding="utf-8")
    if template.count("__DATA__") != 1:
        sys.exit("ERREUR : le gabarit doit contenir exactement un __DATA__")
    payload = json.dumps(data, ensure_ascii=False, indent=1)
    payload = payload.replace("</", "<\\/").replace("<!--", "<\\u0021--")
    html = template.replace("__DATA__", payload)
    Path(args.sortie).write_text(html, encoding="utf-8")
    n = len(data["essais"] if isinstance(data, dict) else data)
    print(f"OK : {n} essais rendus dans {args.sortie} ({len(html.encode('utf-8')) // 1024} Ko), {len(warnings)} avertissement(s)")


if __name__ == "__main__":
    main()
