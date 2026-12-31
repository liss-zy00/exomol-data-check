# ExoMol data check

**The ready-made ExoMolOP opacity tables of FeH, TiH and AlF absorb about twice as much light as they should. In the ExoMol files, two isotopologues also carry the energy levels of a different molecule, and several older lists have partition functions that do not match their own levels.**

[ExoMol](https://www.exomol.com/) provides the line lists used to look for molecules in the atmospheres of planets and cool stars. Each list has a file with energy levels (`.states`), a file with the lines (`.trans`) and a file with the partition function Q(T) (`.pf`). Q should equal the sum over the levels. [ExoMolOP](https://arxiv.org/abs/2009.00687) turns these lists into opacity tables ready for programs such as petitRADTRANS, TauREx, NEMESIS and ARCiS. This project checks both.

## Findings

Seen on 30 and 31 December 2026.

**1. Three ready-made opacity tables are about two times too strong.** We added up all the absorption in each table and divided it by the sum of its own line list. We tested the 35 lists small enough. At 1000 K, 32 agree within 11 %. Three do not:

![Total absorption of 35 tables compared with their line lists](figures/opacity_tables.png)

| Table | Too strong by | Likely cause |
|---|---|---|
| FeH, MoLLIST | 2.3 at 1000 K, 2.0 from 1500 K up | Q without the factor 2 of the hydrogen spin. The `.pf` file now on the site has it |
| ⁴⁸TiH, MoLLIST | 2.1 to 2.3 from 300 to 3000 K | the same factor, still missing in the `.pf` file |
| AlF, MoLLIST | 2.0 from 300 to 3000 K | every line was listed twice. ExoMol [fixed the line list in July 2022](https://github.com/ExoMol/exomol.com/issues/3), but the tables are still those of September 2020 |

- **FeH and TiH pass a physical limit.** Even with every molecule in the level that absorbs most, a band can only absorb so much. At 1000 K the FeH table reaches 1.34 times that limit near 1 µm, and TiH 1.36 times. This test does not depend on Q.
- **An independent table is lower.** At 1300 K, the FeH table of [EXOPLINES](https://arxiv.org/abs/2104.00264), made by another team from the same original list, absorbs 1.4 times less near 1 µm. It is itself 1.4 times above our sum, so the published tables of FeH do not agree with each other.
- **The petitRADTRANS files have the same excess** for the three molecules. On 31 December 2026, this was the only FeH file in the low-resolution list of the [petitRADTRANS manual](https://petitradtrans.readthedocs.io/en/latest/content/available_opacities.html).
- **What it changes.** With a table two times too strong, a fit to a spectrum tends to find about half of the real amount of that molecule. FeH is one of the main absorbers near 1 µm in L-type brown dwarfs.
- **CO is not explained.** Its table is 10 % above the line list at 1000 K and 19 % at 3000 K, but agrees at 300 K. We did not find the reason.

We did not find an earlier report about FeH or TiH.

**2. Two isotopologues have the levels of another one.**

| List | What is wrong | Evidence |
|---|---|---|
| trans-P₂HD, OY-Trans | the `.states` file is the one of trans-P₂H₂ | same size (80,233,473 bytes) and the first 3 MB are identical |
| ⁸⁹Y¹⁷O, BRYTS | the levels are those of ⁸⁹Y¹⁸O | first vibration at 814.65 cm⁻¹, against 814.68 for ¹⁸O and 855.75 for ¹⁶O. The masses give about 834. The two `.pf` files are identical |

**3. Partition functions too low or too high at low temperature.** The sum over the list's own levels agrees with independent sources; the `.pf` file does not.

| List | T (K) | Q in `.pf` | Sum of levels | Independent value |
|---|---|---|---|---|
| OH⁺, MoLLIST | 150 | 19.16 | 40.20 | 40.20 (CDMS) |
| OH⁺, MoLLIST | 300 | 59.94 | 78.43 | 78.43 (CDMS) |
| AlF, MoLLIST | 100 | 246.9 | 1521 | 1521 (Barklem & Collet) |
| AlF, MoLLIST | 300 | 2726 | 4665 | 4665 (Barklem & Collet) |
| ⁷LiF, MoLLIST | 300 | 936 | 1273 | 1273 (Barklem & Collet) |
| CrH, MoLLIST | 100 | 185.9 | 140.2 | 140.3 (Barklem & Collet) |
| CaF, MoLLIST | 300 | 1197 | 1300, or 2601 with the electron spin (see 4) | 2648 (Barklem & Collet) |

A likely cause is a polynomial meant for 1000 K and above (Sauval & Tatum 1984) used at all temperatures. Barklem & Collet values were multiplied by the nuclear spin weight, to follow ExoMol's convention.

**4. A missing weight in one of the two files.** Using both files together gives intensities wrong by this factor.

| List | `.pf` divided by sum of levels | Cause |
|---|---|---|
| ¹³CH, MoLLIST | 0.25 | `.pf` lacks the nuclear weight 4 used in the levels |
| CaF, MoLLIST | 2.0 at 1000 K | levels lack the factor 2 of the electron spin |
| ⁴⁸TiH, MoLLIST | 0.44 at 300 K, 0.65 at 1000 K | `.pf` lacks the factor 2 of the hydrogen spin. Twice the value of Barklem & Collet gives 388 at 300 K, against 381 from the levels and 169 in the `.pf` |
| ¹²CH, MoLLIST | 0.53 at 1000 K | extra levels labelled B(²Σ⁻) that mostly repeat ground-state levels. Here the `.pf` is the right one |
| ⁶LiF, MoLLIST | 1.14 at 1000 K | `.pf` looks like that of ⁷LiF times 6/8, without the change of mass |

**5. C₃, AtLast.** The `.pf` of ¹²C₃ is 22 % above the sum of the current levels at 100 K and 17 % above at 300 K.

**6. ExoAtom, neutral niobium (Kurucz).** Q is too high by exactly 8 at every temperature checked: 23.69 at 1000 K, against 15.69 from the levels. The lowest level has weight 2 but seems to count as 10. The same error is in the original Kurucz file, `partfn4100.dat`.

**The rest is in good shape.** In 192 of the 213 lists that could be fully read, Q matches the levels within 0.2 % at 100, 296 and 1000 K. In ExoAtom, all 2.46 million levels follow g = 2J + 1.

## Find what you need

| You want | Go to |
|---|---|
| Q against the levels, 11 lists, 20 to 3000 K | [`results/pf_vs_levels.csv`](results/pf_vs_levels.csv) |
| Each opacity table against its line list, 35 lists | [`results/opacity_tables.csv`](results/opacity_tables.csv) |
| FeH and TiH against the physical limit | [`results/opacity_ceiling.csv`](results/opacity_ceiling.csv) |

## Reproduce

```bash
python code/check.py                 # partition functions
python code/opacity.py FeH TiH AlF   # opacity tables; without names, all 35 lists (slow)
python code/figure.py
```

Python 3 and numpy, plus pandas for `opacity.py` and matplotlib for the figure. The scripts download what they need from ExoMol.

## Limits

- Independent work, not peer reviewed. Not yet confirmed by ExoMol.
- For P₂HD, only the size and the first 3 MB of the files were compared. The transition files were not checked.
- 37 very large lists, such as CH₄ and NH₃, were not compared with their partition functions.
- The tables were compared at 10 bar, where the lines are wider than the steps of the table. At low pressure the steps miss most narrow lines, so the sum cannot be tested this way.
- For FeH and TiH, the right strength uses Q from Barklem & Collet, which depends on excited states that are not well measured.
- The other ExoMolOP tables, with larger line lists (H₂O, CH₄, TiO and others), were not tested.
- We did not repeat any published fit with corrected tables, so the effect on published amounts is an estimate.
- The cause of the FeH excess was inferred from the numbers. We did not see the files used in 2020.
- An AI (Claude) helped with the analysis and the checks.

## Cite and reuse

See [`CITATION.cff`](CITATION.cff). Please also cite ExoMol: Tennyson et al. 2024, JQSRT 326, 109083, and ExoMolOP: Chubb et al. 2021, A&A 646, A21. Independent partition functions: Barklem & Collet 2016, A&A 588, A96. Code under the [MIT licence](LICENSE).
