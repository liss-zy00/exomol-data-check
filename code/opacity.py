"""Compare the ready-made ExoMolOP opacity tables with their own line lists.

For each list: total absorption in the TauREx table (10 bar) divided by the sum of the line intensities.
It reads only the slices it needs over the network, but the line lists are downloaded (up to 20 MB each).
Usage: python code/opacity.py                    all the lists below
       python code/opacity.py FeH TiH AlF        only these molecules
"""
import bz2, csv, io, os, struct, sys, urllib.request
import numpy as np
import pandas as pd

C2, C = 1.438776877, 2.99792458e10
LISTS = """AlF/27Al-19F/MoLLIST BeH/9Be-1H/Darby-Lewis CH/12C-1H/MoLLIST CO/12C-16O/Li2015 CP/12C-31P/MoLLIST CS/12C-32S/JnK
CaCl/40Ca-35Cl/MoLLIST-CaCl CaCl/40Ca-37Cl/MoLLIST-CaCl CaF/40Ca-19F/MoLLIST CaH/40Ca-1H/XAB CrH/52Cr-1H/MoLLIST FeH/56Fe-1H/MoLLIST
HD_p/1H-2H_p/ADJSAAM HF/1H-19F/Coxon-Hajig HeH_p/4He-1H_p/ADJSAAM KCl/39K-35Cl/Barton KF/39K-19F/MoLLIST LiCl/7Li-35Cl/MoLLIST
LiF/7Li-19F/MoLLIST LiH/7Li-1H/CLT MgH/24Mg-1H/XAB MgH/25Mg-1H/XAB MgH/26Mg-1H/XAB NaCl/23Na-35Cl/Barton NaF/23Na-19F/MoLLIST
NaH/23Na-1H/Rivlin OH_p/16O-1H_p/MoLLIST PH/31P-1H/LaTY PN/31P-14N/PaiN PN/31P-15N/PaiN SH/32S-1H/GYT ScH/45Sc-1H/LYT
SiH/28Si-1H/SiGHTLY SiS/28Si-32S/UCTY TiH/48Ti-1H/MoLLIST""".split()
NW = 76744                                       # wavenumber points in every R = 15000 table


def get(url, start=None, size=None):
    h = {} if start is None else {"Range": f"bytes={start}-{start + size - 1}"}
    with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=300) as r:
        return r.read()


class Table:
    """Minimal reader for the contiguous arrays in these HDF5 files."""
    def __init__(self, base):
        self.url = base + ".R15000_0.3-50mu.xsec.TauREx.h5"
        head, blocks = get(self.url, 0, 16384), {}
        for j in range(2, len(head) - 16):
            if head[j - 1] == 1 and head[j - 2] in (3, 4):          # contiguous data layout message
                at, size = struct.unpack("<QQ", head[j:j + 16])
                if 0 < at < 8e8 and 80 <= size < 8e8 and size % 8 == 0:
                    blocks[at] = size // 8
        self.at, n = max(blocks.items(), key=lambda b: b[1])
        self.w = self.read(next(a for a, k in blocks.items() if k == NW), NW)
        small = [self.read(a, k) for a, k in sorted(blocks.items()) if k < 100 and (n // NW) % k == 0]
        self.T = next(v for v in small if v.max() > 1000)
        self.P = next(v for v in small if v.max() <= 1000 and len(v) * len(self.T) * NW == n)

    def read(self, at, n):
        return np.frombuffer(get(self.url, at, 8 * n), "<f8")

    def total(self, T, P, lo=0, hi=1e9):
        i, p = np.abs(self.T - T).argmin(), np.abs(np.log10(self.P / P)).argmin()
        assert self.T[i] == T
        k = (self.w >= lo) & (self.w < hi)
        return abs(np.trapezoid(self.read(self.at + (p * len(self.T) + i) * NW * 8, NW)[k], self.w[k]))


def lines(base):
    read = lambda e, c: pd.read_csv(io.BytesIO(bz2.decompress(get(base + e))), sep=r"\s+", header=None, usecols=c).values.astype(float)
    s, t = read(".states.bz2", [0, 1, 2]), read(".trans.bz2", [0, 1, 2])
    E, g = np.full(int(s[:, 0].max()) + 1, np.nan), np.zeros(int(s[:, 0].max()) + 1)
    E[s[:, 0].astype(int)], g[s[:, 0].astype(int)] = s[:, 1], s[:, 2]
    u, l = t[:, 0].astype(int), t[:, 1].astype(int)
    q = np.array([x.split()[:2] for x in get(base + ".pf").decode().splitlines() if x.strip()], float)
    nu = E[u] - E[l]
    return dict(nu=nu, low=l, El=E[l], gl=g[l], b=t[:, 2] * g[u] / (8 * np.pi * C * nu ** 2), q=q, E=s[:, 1], g=s[:, 2])


# Partition function of Barklem & Collet 2016 (table 6), times 2 for the nuclear spin of hydrogen
BC = {"FeH": {300: 219.64, 500: 492.71, 1000: 1826.64, 1500: 4532.60, 2000: 9174.56, 3000: 26309.0},
      "TiH": {300: 387.87, 500: 824.74, 1000: 2757.88, 1500: 6454.60, 2000: 12563.0, 3000: 34935.6}}
BANDS = {"FeH": (9000, 10400), "TiH": (10000, 11000)}

if __name__ == "__main__":
    want = sys.argv[1:]
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results")
    rows, ceil = [], []
    for name in LISTS:
        mol, iso, ds = name.split("/")
        if want and mol not in want:
            continue
        base = f"https://www.exomol.com/db/{name}/{iso}__{ds}"
        L, tab = lines(base), Table(base)
        k = (L["nu"] > tab.w.min()) & (L["nu"] < tab.w.max())
        S = lambda T, m: (L["b"] * np.exp(-C2 * L["El"] / T) * (1 - np.exp(-C2 * L["nu"] / T)))[m].sum()   # times 1/Q
        for T in (300, 1000, 2000, 3000):
            Qp, Qs, t = np.interp(T, *L["q"].T), (L["g"] * np.exp(-C2 * L["E"] / T)).sum(), tab.total(T, 10)
            rows.append([f"{iso}__{ds}", T, round(t * Qp / S(T, k), 3), round(t * Qs / S(T, k), 3)])
        print(name, rows[-3][2:], flush=True)
        if mol in BANDS:                         # the most that any mix of levels can absorb in the band
            lo, hi = BANDS[mol]; m = (L["nu"] >= lo) & (L["nu"] < hi)
            top = np.bincount(L["low"][m], weights=(L["b"] / L["gl"])[m]).max()
            for T, Q in BC[mol].items():
                t = tab.total(T, 10, lo, hi)
                ceil.append([mol, f"{lo}-{hi}", T, f"{t:.3e}", f"{top:.3e}", round(t / top, 2), f"{S(T, m) / Q:.3e}", round(t * Q / S(T, m), 2)])
    if not want or want == ["FeH", "TiH"]:
        with open(os.path.join(out, "opacity_ceiling.csv"), "w", newline="", encoding="utf8") as f:
            w = csv.writer(f); w.writerow("molecule band_cm-1 T_K table_cm_per_molecule physical_ceiling table_over_ceiling lines_with_independent_Q table_over_lines".split()); w.writerows(ceil)
    if not want:
        with open(os.path.join(out, "opacity_tables.csv"), "w", newline="", encoding="utf8") as f:
            w = csv.writer(f); w.writerow(["list", "T_K", "table_over_lines_with_pf", "table_over_lines_with_sum_of_levels"]); w.writerows(rows)
    for c in ceil: print(*c)
