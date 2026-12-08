"""Carte BDBV au format large (carte à gauche, étiquettes et légende à droite),
calée sur la hauteur du bloc de chiffres du bulletin.

    python carte_bdbv_wide.py --html trends.html --end 2026-12-05 --days 29 --w 2.92 --h 1.55
    (sans --html : télécharge la page du tableau de bord INRB-UMIE ; nécessite carte_bdbv.py dans le même dossier)
"""
import argparse, datetime as dt, sys
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import PolyCollection
from matplotlib.patches import Patch, Rectangle
from carte_bdbv import load_dashboard, rings, NAVY, TINT, GREY, EDGE


def build(D, period_end, period_days, out, W, H):
    plt.rcParams.update({"font.family": "Liberation Sans", "font.size": 6.5,
                         "savefig.dpi": 400, "legend.frameon": False})
    ct = D["confirmed_timeseries"]
    dates = [dt.date.fromisoformat(d) for d in ct["dates"]]
    end = dt.date.fromisoformat(period_end)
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
    (x0, y0), (x1, y1) = pts.min(0) - 0.3, pts.max(0) + 0.3

    fig = plt.figure(figsize=(W, H))
    title_h = 0.16                                   # inches kept for the title
    map_h = H - title_h
    map_w = map_h * (x1 - x0) / (y1 - y0)
    ax = fig.add_axes([0, 0, map_w / W, map_h / H])
    ax.add_collection(PolyCollection(polys, facecolors=fcs, edgecolors="white", linewidths=0.2))
    for f in D["province_boundaries"]["features"]:
        for r in rings(f["geometry"]):
            ax.plot(r[:, 0], r[:, 1], color=EDGE, lw=0.4)
    ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.set_aspect("equal", adjustable="box")
    ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(False)

    # inset: whole DRC, bottom-left corner of the map
    ins = ax.inset_axes([0.0, 0.0, 0.30, 0.34])
    allp = [r for f in feats for r in rings(f["geometry"])]
    ins.add_collection(PolyCollection(allp, edgecolors="none", facecolors=[
        col.get(cls.get(f["properties"]["nom"]), GREY) for f in feats for _ in rings(f["geometry"])]))
    a = np.vstack(allp)
    ins.set_xlim(a[:, 0].min() - 0.5, a[:, 0].max() + 0.5)
    ins.set_ylim(a[:, 1].min() - 0.5, a[:, 1].max() + 0.5)
    ins.set_aspect("equal"); ins.set_xticks([]); ins.set_yticks([]); ins.set_facecolor("white")
    for sp in ins.spines.values():
        sp.set_linewidth(0.4); sp.set_color(EDGE)
    ins.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, lw=0.5, ec="black", clip_on=False))
    ins.text(0.05, 0.04, "DRC", transform=ins.transAxes, ha="left", va="bottom", fontsize=6)

    # right column: labelled zones (top) and legend (bottom)
    cent = {f["properties"]["nom"]: max(rings(f["geometry"]), key=len).mean(0) for f in feats}
    top = sorted(cum, key=cum.get, reverse=True)[:3]
    lx = map_w / W + 0.04
    ys = [0.78, 0.55, 0.32]
    for z, ly in zip(sorted(top, key=lambda z: -cent[z][1]), ys):
        x, y = cent[z]
        ax.plot(x, y, "o", ms=2, color="white", mec="black", mew=0.5, zorder=5)
        ax.annotate(f"{z}: {cum[z]:,}".replace(",", " "), (x, y),
                    xytext=(lx, ly), textcoords="figure fraction", fontsize=6.5,
                    ha="left", va="center", annotation_clip=False,
                    arrowprops=dict(arrowstyle="-", lw=0.45, color="black", shrinkA=1, shrinkB=0, relpos=(0, 0.5)))
    n_new, n_aff = sum(v == 2 for v in cls.values()), len(cls)
    fig.legend(handles=[Patch(fc=NAVY, label=f"New cases ({n_new} zones)"),
                        Patch(fc=TINT, label=f"Earlier only ({n_aff - n_new})"),
                        Patch(fc=GREY, label="No case")],
               loc="lower left", bbox_to_anchor=(0.905 * map_w / W, 0.0), fontsize=6.5,
               handlelength=1.1, handleheight=0.9, labelspacing=0.3, borderaxespad=0,
               frameon=False)
    d0, d1 = dates[i_start], dates[i_end]
    span = f"{d0:%-d}–{d1:%-d %b %Y}" if d0.month == d1.month else f"{d0:%-d %b}–{d1:%-d %b %Y}"
    fig.text(0, 1, f"Confirmed cases by health zone, {span}",
             fontsize=7, ha="left", va="top", color="#1B365D", fontweight="bold")
    fig.savefig(out)
    return dict(start=dates[i_start], end=dates[i_end], n_new=n_new, n_aff=n_aff,
                top=[(z, cum[z]) for z in top], map_w=round(map_w, 2))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--html"); p.add_argument("--end", default="2026-11-27")
    p.add_argument("--days", type=int, default=21); p.add_argument("--out", default="carte_bdbv_wide.png")
    p.add_argument("--w", type=float, default=2.92); p.add_argument("--h", type=float, default=1.55)
    a = p.parse_args()
    print(build(load_dashboard(a.html), a.end, a.days, a.out, a.w, a.h))
