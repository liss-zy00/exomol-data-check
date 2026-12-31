"""Draw figures/opacity_tables.png from results/opacity_tables.csv and results/opacity_ceiling.csv."""
import csv, os
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
rows = list(csv.DictReader(open(f"{R}/results/opacity_tables.csv", encoding="utf8")))
tih = [r for r in csv.DictReader(open(f"{R}/results/opacity_ceiling.csv", encoding="utf8")) if r["molecule"] == "TiH" and r["T_K"] == "1000"][0]
# partition function used: the .pf file, or the sum of the levels where the .pf is the wrong one (see README), or Barklem & Collet for TiH
LEVELS, v = ("27Al-19F", "40Ca-19F", "7Li-19F"), {}
for r in rows:
    if r["T_K"] == "1000":
        iso = r["list"].split("__")[0]
        v[iso] = float(r["table_over_lines_with_sum_of_levels" if iso in LEVELS else "table_over_lines_with_pf"])
v["48Ti-1H"] = float(tih["table_over_lines"])
name = {"56Fe-1H": "FeH", "48Ti-1H": "TiH", "27Al-19F": "AlF", "12C-16O": "CO"}
o = sorted(v.items(), key=lambda x: x[1])
fig, ax = plt.subplots(figsize=(8, 3.6), dpi=170)
ax.axhline(1, color="#8a8a86", lw=1, zorder=1)
for i, (k, y) in enumerate(o):
    bad = y > 1.5
    ax.plot(i, y, "o", ms=8, color="#d1495b" if bad else "#2a6fbb", mec="white", mew=1, zorder=3)
    if k in name:
        ax.annotate(f"{name[k]}  {y:.2f}", (i, y), xytext=(-9, 0 if bad else 9), textcoords="offset points", ha="right", va="center", fontsize=10, color="#222")
ax.set_ylim(0.7, 2.5); ax.set_xlim(-1, len(o)); ax.set_xticks([])
ax.set_xlabel(f"{len(o)} line lists, in order", color="#444"); ax.set_ylabel("Table ÷ line list, 1000 K", color="#444")
ax.annotate("table equals its line list", (0.2, 1), xytext=(0, 5), textcoords="offset points", fontsize=9, color="#666")
ax.grid(axis="y", color="#ececea", lw=.8); ax.set_axisbelow(True)
for s in ("top", "right", "bottom"): ax.spines[s].set_visible(False)
fig.tight_layout(); fig.savefig(f"{R}/figures/opacity_tables.png")
