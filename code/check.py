"""Compare ExoMol partition functions (.pf) with the direct sum over the levels (.states.bz2). Downloads about 40 MB."""
import bz2, csv, os, urllib.request
import numpy as np

URL, C2 = "https://www.exomol.com/db/", 1.438776877
LISTS = [("OH_p", "16O-1H_p", "MoLLIST"), ("AlF", "27Al-19F", "MoLLIST"), ("LiF", "7Li-19F", "MoLLIST"), ("LiF", "6Li-19F", "MoLLIST"),
         ("CrH", "52Cr-1H", "MoLLIST"), ("CaF", "40Ca-19F", "MoLLIST"), ("CH", "13C-1H", "MoLLIST"), ("CH", "12C-1H", "MoLLIST"),
         ("TiH", "48Ti-1H", "MoLLIST"), ("C3", "12C3", "AtLast"), ("YO", "89Y-17O", "BRYTS")]
T = (20, 50, 100, 150, 300, 500, 1000, 2000, 3000)

def get(m, s, d, ext):
    with urllib.request.urlopen(f"{URL}{m}/{s}/{d}/{s}__{d}.{ext}", timeout=300) as r:
        return r.read()

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results", "pf_vs_levels.csv")
with open(out, "w", newline="", encoding="utf8") as h:
    w = csv.writer(h); w.writerow(["list", "T_K", "Q_in_pf", "Q_sum_of_levels", "pf_over_sum"])
    for m, s, d in LISTS:
        rows = [l.split()[1:3] for l in bz2.decompress(get(m, s, d, "states.bz2")).decode().splitlines() if l.strip()]
        E, g = np.array(rows, float).T
        q = {float(a[0]): float(a[1]) for a in (l.split() for l in get(m, s, d, "pf").decode().splitlines()) if a}
        for t in T:
            if t in q:
                z = float((g * np.exp(-C2 * E / t)).sum())
                w.writerow([f"{s}__{d}", t, q[t], round(z, 3), round(q[t] / z, 4)])
        print(s, d, len(E), "levels")
for m, s, d in [("trans-P2H2", "trans-31P2-1H2", "OY-Trans"), ("trans-P2H2", "trans-31P2-1H-2H", "OY-Trans")]:
    r = urllib.request.urlopen(urllib.request.Request(f"{URL}{m}/{s}/{d}/{s}__{d}.states.bz2", method="HEAD"), timeout=60)
    print(s, r.headers["Content-Length"], "bytes", r.headers["Last-Modified"])
