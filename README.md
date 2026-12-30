# ExoMol data check

**In ExoMol, two isotopologues carry the energy levels of a different molecule, and several older lists have partition functions that do not match their own levels. For OH⁺ at 150 K the listed value is 2.1 times too low. For AlF at 100 K it is 6.2 times too low.**

[ExoMol](https://www.exomol.com/) provides the line lists used to look for molecules in the atmospheres of planets and cool stars. Each list has a file with energy levels (`.states`) and a file with the partition function Q(T) (`.pf`). Q should equal the sum over the levels. This project checks that.

## Findings

Seen on 30 December 2026.

**1. Two isotopologues have the levels of another one.**

| List | What is wrong | Evidence |
|---|---|---|
| trans-P₂HD, OY-Trans | the `.states` file is the one of trans-P₂H₂ | same size (80,233,473 bytes) and the first 3 MB are identical |
| ⁸⁹Y¹⁷O, BRYTS | the levels are those of ⁸⁹Y¹⁸O | first vibration at 814.65 cm⁻¹, against 814.68 for ¹⁸O and 855.75 for ¹⁶O. The masses give about 834. The two `.pf` files are identical |

**2. Partition functions too low or too high at low temperature.** The sum over the list's own levels agrees with independent sources; the `.pf` file does not.

| List | T (K) | Q in `.pf` | Sum of levels | Independent value |
|---|---|---|---|---|
| OH⁺, MoLLIST | 150 | 19.16 | 40.20 | 40.20 (CDMS) |
| OH⁺, MoLLIST | 300 | 59.94 | 78.43 | 78.43 (CDMS) |
| AlF, MoLLIST | 100 | 246.9 | 1521 | 1521 (Barklem & Collet) |
| AlF, MoLLIST | 300 | 2726 | 4665 | 4665 (Barklem & Collet) |
| ⁷LiF, MoLLIST | 300 | 936 | 1273 | 1273 (Barklem & Collet) |
| CrH, MoLLIST | 100 | 185.9 | 140.2 | 140.3 (Barklem & Collet) |
| CaF, MoLLIST | 300 | 1197 | 1300, or 2601 with the electron spin (see 3) | 2648 (Barklem & Collet) |

A likely cause is a polynomial meant for 1000 K and above (Sauval & Tatum 1984) used at all temperatures. Barklem & Collet values were multiplied by the nuclear spin weight, to follow ExoMol's convention.

**3. A missing weight in one of the two files.** Using both files together gives intensities wrong by this factor.

| List | `.pf` divided by sum of levels | Cause |
|---|---|---|
| ¹³CH, MoLLIST | 0.25 | `.pf` lacks the nuclear weight 4 used in the levels |
| CaF, MoLLIST | 2.0 at 1000 K | levels lack the factor 2 of the electron spin |
| ⁴⁸TiH, MoLLIST | 0.44 at 300 K, 0.65 at 1000 K | not identified |
| ¹²CH, MoLLIST | 0.53 at 1000 K | extra levels labelled B(²Σ⁻) that mostly repeat ground-state levels. Here the `.pf` is the right one |
| ⁶LiF, MoLLIST | 1.14 at 1000 K | `.pf` looks like that of ⁷LiF times 6/8, without the change of mass |

**4. C₃, AtLast.** The `.pf` of ¹²C₃ is 22 % above the sum of the current levels at 100 K and 17 % above at 300 K.

**5. ExoAtom, neutral niobium (Kurucz).** Q is too high by exactly 8 at every temperature checked: 23.69 at 1000 K, against 15.69 from the levels. The lowest level has weight 2 but seems to count as 10. The same error is in the original Kurucz file, `partfn4100.dat`.

**The rest is in good shape.** In 192 of the 213 lists that could be fully read, Q matches the levels within 0.2 % at 100, 296 and 1000 K. In ExoAtom, all 2.46 million levels follow g = 2J + 1.

## Find what you need

| You want | Go to |
|---|---|
| Q against the levels, 11 lists, 20 to 3000 K | [`results/pf_vs_levels.csv`](results/pf_vs_levels.csv) |
| The message to ExoMol | [`notice_to_exomol.md`](notice_to_exomol.md) |

## Reproduce

```bash
python code/check.py
```

Python 3 and numpy. It downloads the files from ExoMol.

## Limits

- Independent work, not peer reviewed. Not yet confirmed by ExoMol.
- For P₂HD, only the size and the first 3 MB of the files were compared. The transition files were not checked.
- 37 very large lists, such as CH₄ and NH₃, were not compared with their partition functions.
- The effect on published studies was not checked.

## Cite and reuse

See [`CITATION.cff`](CITATION.cff). Please also cite ExoMol: Tennyson et al. 2024, JQSRT 326, 109083. Independent partition functions: Barklem & Collet 2016, A&A 588, A96. Code under the [MIT licence](LICENSE).
