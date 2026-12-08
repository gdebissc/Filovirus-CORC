"""Carte de l'épidémie BDBV (RDC) pour le bulletin CORC Filovirus.

Lit les données intégrées au tableau de bord INRB-UMIE
(https://inrb-umie.github.io/BDBV2026-Epidemic_Dashboard/trends.html, copie brute du dépôt GitHub)
et trace les zones de santé avec cas confirmés : nouveaux cas sur la période / cas antérieurs seulement.

Usage :
    python carte_bdbv.py                          # période = 21 jours se terminant au dernier rapport
    python carte_bdbv.py --end 2026-11-21 --days 15 --out carte.png
    python carte_bdbv.py --html trends.html       # depuis une copie locale de la page
"""
import argparse, datetime as dt, json, re, urllib.request

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import PolyCollection
from matplotlib.patches import Patch, Rectangle

RAW_URL = ("https://raw.githubusercontent.com/inrb-umie/"
           "BDBV2026-Epidemic_Dashboard/main/trends.html")
NAVY, TINT, GREY, EDGE = "#1B365D", "#9FD3EF", "#EDEDED", "#7A7A7A"   # charte OMS


def load_dashboard(html_path=None):
    if html_path:
        html = open(html_path, encoding="utf-8").read()
    else:
        req = urllib.request.Request(RAW_URL, headers={"User-Agent": "python"})
        html = urllib.request.urlopen(req, timeout=60).read().decode("utf-8", "replace")
    for block in re.findall(r"<script[^>]*>(.*?)</script>", html, re.S):
        if block.lstrip().startswith('{"asof"'):
            return json.loads(block)
    raise ValueError("bloc de données du tableau de bord introuvable")


def rings(geom):
    polys = [geom["coordinates"]] if geom["type"] == "Polygon" else geom["coordinates"]
    return [np.asarray(p[0]) for p in polys]          # contours extérieurs


def build_map(D, period_end=None, period_days=21, n_labels=3,
              out="carte_bdbv.png", width=3.3):
    plt.rcParams.update({"font.size": 8, "savefig.dpi": 400, "savefig.bbox": "tight",
                         "legend.frameon": False})
    ct = D["confirmed_timeseries"]
    dates = [dt.date.fromisoformat(d) for d in ct["dates"]]
    end = dt.date.fromisoformat(period_end) if period_end else dates[-1]
    start = end - dt.timedelta(days=period_days)
    i_end = max(i for i, d in enumerate(dates) if d <= end)
    i_start = max(i for i, d in enumerate(dates) if d <= start)
    cum = {z: s[i_end] or 0 for z, s in ct["by_nom"].items()}
    new = {z: (s[i_end] or 0) - (s[i_start] or 0) for z, s in ct["by_nom"].items()}
    cls = {z: (2 if new[z] > 0 else 1) for z in cum if cum[z] > 0}
    col = {2: NAVY, 1: TINT}

    feats = D["geometry"]["features"]
    polys, fcs, aff = [], [], []
    for f in feats:
        z = f["properties"]["nom"]
        for r in rings(f["geometry"]):
            polys.append(r); fcs.append(col.get(cls.get(z), GREY))
            if z in cls:
                aff.append(r)
    pts = np.vstack(aff)
    (x0, y0), (x1, y1) = pts.min(0) - 0.4, pts.max(0) + 0.4
    x1m = x1 + 2.6                                    # marge est pour les étiquettes
    h = width * (y1 - y0) / (x1m - x0); leg = 0.55
    fig = plt.figure(figsize=(width, h + leg))
    ax = fig.add_axes([0, leg / (h + leg), 1, h / (h + leg)])
    ax.add_collection(PolyCollection(polys, facecolors=fcs, edgecolors="white", linewidths=0.25))
    for f in D["province_boundaries"]["features"]:
        for r in rings(f["geometry"]):
            ax.plot(r[:, 0], r[:, 1], color=EDGE, lw=0.5)
    ax.set_xlim(x0, x1m); ax.set_ylim(y0, y1); ax.set_aspect("equal", adjustable="box")
    ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(False)

    # étiquettes : zones au plus grand cumul de cas confirmés
    cent = {f["properties"]["nom"]: max(rings(f["geometry"]), key=len).mean(0) for f in feats}
    top = sorted(cum, key=cum.get, reverse=True)[:n_labels]
    ys = np.linspace(y1 - 0.2 * (y1 - y0), y0 + 0.4 * (y1 - y0), n_labels)
    for z, ly in zip(sorted(top, key=lambda z: -cent[z][1]), ys):
        x, y = cent[z]
        ax.annotate(f"{z}\n{cum[z]:,} cases".replace(",", " "), (x, y),
                    xytext=(x1 + 0.35, ly), fontsize=7, ha="left", va="center",
                    arrowprops=dict(arrowstyle="-", lw=0.5, color="black", shrinkA=0, shrinkB=0))
        ax.plot(x, y, "o", ms=2, color="white", mec="black", mew=0.5, zorder=5)

    n_new, n_aff = sum(v == 2 for v in cls.values()), len(cls)
    fig.legend(handles=[Patch(fc=NAVY, label=f"New confirmed cases in period ({n_new} zones)"),
                        Patch(fc=TINT, label=f"Earlier cases only ({n_aff - n_new} zones)"),
                        Patch(fc=GREY, label="No confirmed case")],
               loc="upper left", bbox_to_anchor=(0.0, leg / (h + leg)), fontsize=7,
               handlelength=1.2, borderaxespad=0.2)
    fig.text(0, 1, f"Confirmed BDBV cases by health zone, "
                   f"{dates[i_start]:%-d %b}–{dates[i_end]:%-d %b %Y}",
             fontsize=8, ha="left", va="bottom")

    # carton de situation : RDC entière
    ins = ax.inset_axes([0.0, 0.0, 0.27, 0.32])
    allp = [r for f in feats for r in rings(f["geometry"])]
    ins.add_collection(PolyCollection(allp, edgecolors="none", facecolors=[
        col.get(cls.get(f["properties"]["nom"]), GREY) for f in feats for _ in rings(f["geometry"])]))
    a = np.vstack(allp)
    ins.set_xlim(a[:, 0].min() - 0.5, a[:, 0].max() + 0.5)
    ins.set_ylim(a[:, 1].min() - 0.5, a[:, 1].max() + 0.5)
    ins.set_aspect("equal"); ins.set_xticks([]); ins.set_yticks([]); ins.set_facecolor("white")
    for sp in ins.spines.values():
        sp.set_linewidth(0.4); sp.set_color(EDGE)
    ins.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, lw=0.6, ec="black", clip_on=False))
    ins.text(0.06, 0.05, "DRC", transform=ins.transAxes, ha="left", va="bottom", fontsize=7)

    fig.savefig(out)
    return fig, dict(asof=D["asof"], start=dates[i_start], end=dates[i_end],
                     n_new=n_new, n_aff=n_aff, top=[(z, cum[z]) for z in top])


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--end", help="fin de période AAAA-MM-JJ (défaut : dernier rapport)")
    p.add_argument("--days", type=int, default=21, help="durée de la période (jours)")
    p.add_argument("--labels", type=int, default=3, help="nombre de zones étiquetées")
    p.add_argument("--html", help="copie locale de trends.html")
    p.add_argument("--out", default="carte_bdbv.png")
    a = p.parse_args()
    _, info = build_map(load_dashboard(a.html), a.end, a.days, a.labels, a.out)
    print(info)
