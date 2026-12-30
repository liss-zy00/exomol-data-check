Title: Some .states / .pf files that do not match (P2HD, 89Y-17O, OH+, AlF, LiF and others)

Hello, and thank you for keeping ExoMol open. While comparing each `.pf` file with the sum over its `.states` file, I found a few lists that look wrong (files seen on 30 December 2026).

**Levels of another isotopologue**
- `trans-31P2-1H-2H__OY-Trans.states.bz2` has the same size as `trans-31P2-1H2__OY-Trans.states.bz2` (80,233,473 bytes), and the first 3 MB are identical.
- `89Y-17O__BRYTS`: v=1 is at 814.65 cm-1, as in 89Y-18O (814.68). 89Y-16O has 855.75, so about 834 is expected. The two `.pf` files are identical.

**.pf wrong at low temperature (MoLLIST)**. The sum over the levels agrees with CDMS or Barklem & Collet.

| List | T (K) | .pf | Sum of levels |
|---|---|---|---|
| 16O-1H_p | 150 | 19.16 | 40.20 |
| 27Al-19F | 100 | 246.9 | 1521 |
| 27Al-19F | 300 | 2726 | 4665 |
| 7Li-19F | 300 | 936 | 1273 |
| 52Cr-1H | 100 | 185.9 | 140.2 |

This looks like a high-temperature polynomial used below its range.

**Weights that differ between the two files**
- `13C-1H__MoLLIST`: the `.pf` lacks the nuclear weight 4 used in the levels.
- `40Ca-19F__MoLLIST`: the levels seem to lack the factor 2 of the electron spin. The `.pf` is also too low at low temperature.
- `48Ti-1H__MoLLIST`: the `.pf` is below the sum of the levels (169 against 381 at 300 K).
- `12C-1H__MoLLIST`: levels labelled B(2Sigma-) below 20,000 cm-1 mostly repeat X levels, so the sum is about twice the `.pf`. The `.pf` looks right.
- `6Li-19F__MoLLIST`: the `.pf` looks like the 7Li-19F one times 6/8, about 14 % too high at 1000 K.

**Others**
- `12C3__AtLast.pf` is 22 % above the sum of the current levels at 100 K.
- ExoAtom `Nb__Kurucz.pf` is too high by 8.0 at all temperatures I checked. The same offset is in Kurucz's `partfn4100.dat`.

Tables and a short script: https://github.com/liss-zy00/exomol-data-check

I may have missed a convention in some of these, so please correct me if so.
