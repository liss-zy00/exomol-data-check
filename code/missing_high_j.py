"""P2H2 and P2HD: Q in the .pf file against the classical rotor times the vibrational sum, both from the list's own levels. Downloads 170 MB."""
import bz2, csv, os, urllib.request
import numpy as np

URL, C2 = "https://www.exomol.com/db/", 1.438776877
# molecule, isotopologue, list, total nuclear weight divided by the symmetry number
LISTS = [("cis-P2H2", "cis-31P2-1H2", "OY-Cis", 8), ("trans-P2H2", "trans-31P2-1H2", "OY-Trans", 8), ("trans-P2H2", "trans-31P2-1H-2H", "OY-Trans", 24)]

def get(m, s, d, ext):
    with urllib.request.urlopen(f"{URL}{m}/{s}/{d}/{s}__{d}.{ext}", timeout=300) as r:
        return r.read()

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results", "missing_high_j.csv")
with open(out, "w", newline="", encoding="utf8") as h:
    w = csv.writer(h); w.writerow(["list", "J_max", "T_K", "Q_in_pf", "Q_expected", "pf_over_expected"])
    for m, s, d, weight in LISTS:
        E, J = np.array([l.split()[1:4:2] for l in bz2.decompress(get(m, s, d, "states.bz2")).splitlines()], float).T
        q = {float(a[0]): float(a[1]) for a in (l.split() for l in get(m, s, d, "pf").decode().splitlines()) if a}
        e = np.sort(E[(J == 1) & (E < 20)])            # B+C, A+C, A+B
        A, B, C = (e[1] + e[2] - e[0]) / 2, (e[0] + e[2] - e[1]) / 2, (e[0] + e[1] - e[2]) / 2
        for t in (10, 20, 50, 100, 200, 296):
            x = weight * np.sqrt(np.pi / (A * B * C) * (t / C2) ** 3) * np.exp(-C2 * E[J == 0] / t).sum()
            w.writerow([f"{s}__{d}", int(J.max()), t, q[t], round(float(x), 1), round(float(q[t] / x), 3)])
        print(s, "A B C", A, B, C, "J max", int(J.max()))
