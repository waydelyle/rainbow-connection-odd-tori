# Exact Rainbow and Strong Rainbow Connection Numbers of Odd Square Tori and Four Odd Rectangular Tori

**Author:** Wayde Lyle, Independent (Isle of Man), ORCID [0009-0002-3379-4540](https://orcid.org/0009-0002-3379-4540)

## Headline Results

For the Cartesian product of cycles $C_m \square C_n$ with diameter $D = \lfloor m/2 \rfloor + \lfloor n/2 \rfloor$, we establish exact rainbow connection numbers $rc$ and strong rainbow connection numbers $src$ achieving the diameter lower bound $D$:

1. **Infinite odd square torus family ([paper/PROOF.md](paper/PROOF.md)):** For every odd integer $n \ge 5$,
   $$rc(C_n \square C_n) = src(C_n \square C_n) = n - 1 = D(C_n \square C_n).$$
   The proof is constructive and self-contained, using a diagonal level coloring $t = (x - y) \bmod n$ built from two explicit cyclic words $H, V$ of length $n$ over $n - 1$ colors. Every pair of vertices admits an explicit rainbow geodesic.
   *(Note on $n = 3$: $C_3 \square C_3$ already satisfies $rc = src = 2 = D$ trivially because $C_3 = K_3$ has $rc(C_3) = src(C_3) = 1$, so subadditivity immediately gives $src(C_3 \square C_3) \le 2$. Odd $n \ge 5$ is the non-trivial regime where $rc(C_n) = src(C_n) = (n + 1)/2 > \lfloor n/2 \rfloor$.)*
2. **Product corollary ([paper/PROOF.md](paper/PROOF.md)):** For any Cartesian product of odd square tori $C_n \square C_n$ ($n \ge 3$ odd) and even cycles $C_{2b}$ ($b \ge 2$), $rc = src = \operatorname{diam}$ via disjoint factor palettes.
3. **Four odd rectangular tori (`witnesses/`):** Explicit verified strong rainbow edge colorings establish $rc = src = D$ for $C_5 \square C_7$ ($5$), $C_5 \square C_9$ ($6$), $C_5 \square C_{11}$ ($7$), and $C_5 \square C_{13}$ ($8$).

For two odd cycles $m, n \ge 5$, the published upper bound is $(m + n)/2 = D + 1$ for both parameters: Wei, Xu, and Wang (2017/2018, [arXiv:1702.07986](https://arxiv.org/abs/1702.07986), DOI [10.1142/S1793830918500398](https://doi.org/10.1142/S1793830918500398), Theorem 1.2) prove $src(C_m \square C_n) \le (m + n)/2 = D + 1$ (which also implies $rc \le D + 1$), and Rocha and Almeida (2017, [ETC / SBC 2017](https://sol.sbc.org.br/index.php/etc/article/view/3184); later Rocha 2020 Theorem 3.16 and Rocha, Almeida, and Zatesko 2022 Theorem 15, DOI [10.1016/j.dam.2021.04.017](https://doi.org/10.1016/j.dam.2021.04.017)) prove $rc(C_m \square C_n) \le (m + n)/2 = D + 1$. The results below close the remaining one-color gap and **save one color for each parameter** ($rc$ and $src$).

| Torus $C_m \square C_n$ | Diameter $D$ | Published $rc$ upper bound | Published $src$ upper bound | Exact $rc$ and $src$ | Evidence |
| --- | ---: | ---: | ---: | ---: | --- |
| $C_n \square C_n$, odd $n \ge 5$ | $n - 1$ | $n$ | $n$ | $n - 1$ | Constructive proof ([paper/PROOF.md](paper/PROOF.md)); verified for all odd $n = 5 \ldots 25$ ($589{,}644$ unordered pairs); explicit witnesses for $n = 5 \ldots 21$ |
| $C_5 \square C_7$ | $5$ | $6$ | $6$ | $5$ | Explicit witness ([witnesses/5x7_5_0_0.edges](witnesses/5x7_5_0_0.edges)), $595$ unordered pairs |
| $C_5 \square C_9$ | $6$ | $7$ | $7$ | $6$ | Explicit witness ([witnesses/5x9_6_0_0.edges](witnesses/5x9_6_0_0.edges)), $990$ unordered pairs |
| $C_5 \square C_{11}$ | $7$ | $8$ | $8$ | $7$ | Explicit witness ([witnesses/5x11_7_0_0.edges](witnesses/5x11_7_0_0.edges)), $1{,}485$ unordered pairs |
| $C_5 \square C_{13}$ | $8$ | $9$ | $9$ | $8$ | Explicit witness ([witnesses/5x13_8_0_0.edges](witnesses/5x13_8_0_0.edges)), $2{,}080$ unordered pairs |

![Rainbow geodesics on the 9 x 9 torus](figures/diagnostic.png)

## Scope, Priority, and Unread-Literature Disclosure

**Worldwide priority remains unconfirmed.** Public literature checks across arXiv, Crossref, zbMATH, Semantic Scholar, HAL, Zenodo, OEIS, and GitHub did not locate a prior proof of $rc = D$ or $src = D$ for odd square tori $n \ge 5$ or the four odd rectangular tori above. However, public metadata searches cannot rule out paywalled full texts, theses, or unindexed work.

In particular, two published papers directly treat the strong rainbow connection number of torus networks $T(m, n)$ and could **not** be read in full text through normal public channels:

1. **I. A. Arputhamary and M. H. Mercy (2015)**, *Strong Rainbow Edge Colouring of Some Interconnection Networks*, *Procedia Computer Science* 57, pp. 338-347, DOI [10.1016/j.procs.2015.07.348](https://doi.org/10.1016/j.procs.2015.07.348). Public abstracts confirm torus networks ($m > 3, n > 3$) are studied, but the exact odd-by-odd formula (and whether it is an upper bound or an equality) could not be directly verified.
2. **D. A. N. Fadlilah and I. K. Budayasa (2022)**, *Bilangan Keterhubungan Pelangi Kuat Graf Kupu-Kupu, Benes, dan Torus*, *MATHunesa: Jurnal Ilmiah Matematika* 10(1), pp. 208-217, DOI [10.26740/mathunesa.v10n1.p208-217](https://doi.org/10.26740/mathunesa.v10n1.p208-217). Public abstracts confirm torus graphs $T(m, n)$ are studied by parity of $m$ and $n$, but the full text could not be retrieved directly during final verification; its exact odd-by-odd statement (upper bound vs. equality) remains unverified in full text.

See [paper/PRIOR_ART.md](paper/PRIOR_ART.md) for the complete bibliography, comparator analysis, and search-coverage boundaries.

## Repository Contents

- [paper/PROOF.md](paper/PROOF.md): Self-contained proof of $rc(C_n \square C_n) = src(C_n \square C_n) = n - 1$ for all odd $n \ge 5$, plus the product corollary and $C_3 \square C_3$ remark.
- [paper/PRIOR_ART.md](paper/PRIOR_ART.md): Published comparators, unread-paper disclosures, and search scope.
- `witnesses/`: 28 ASCII edge-coloring files (9 formula square witnesses `square5.edges` through `square21.edges`, 4 SAT odd rectangular witnesses, 4 SAT odd square witnesses, 7 mixed-parity witnesses reproducing Liang 2012, 3 even calibration witnesses, and 1 intentional negative witness `corrupt.edges`). Each line is `u v c` with $0 \le u < v < mn$ and $0 \le c < k$, where vertex $xn + y$ represents $(x, y) \in \mathbb{Z}_m \times \mathbb{Z}_n$.
- [data/dead_end_ledger.csv](data/dead_end_ledger.csv): Complete 39-row experimental ledger (including all unsolved conflict-cap runs, restricted-symmetry UNSAT runs, and SHA-256 digests of all 28 witness files), with $D + 1$ baselines for both $rc$ and $src$ on all 28 odd-by-odd rows.
- `data/sat_logs/`: Raw SAT run logs consumed by `verification/audit.py`.
- `verification/`:
  - [verification/verify_all.py](verification/verify_all.py): Comprehensive standalone verification suite checking all 11 odd square tori $n = 5, 7, \ldots, 25$ ($589{,}644$ unordered pairs) directly from the `PROOF.md` construction (both constructive routing replay and independent zero-formula shortest-path DAG verification), $C_3 \square C_3$ base case, all 4 odd rectangular tori, all remaining archived witnesses, and 10 hostile negative controls (including an exact $rc = \text{PASS} / src = \text{FAIL}$ separation control).
  - [verification/verify.py](verification/verify.py): Standalone single-file exact all-pairs `src` verifier.
  - [verification/audit.py](verification/audit.py): Re-verifies all 28 archived witnesses, runs structural parser controls, and checks/regenerates `data/dead_end_ledger.csv`.
  - [verification/formula.py](verification/formula.py) and [verification/proof_check.py](verification/proof_check.py): Diagonal coloring generator and constructive lemma tester.
  - [verification/search.cpp](verification/search.cpp) and [verification/build.sh](verification/build.sh): Optional CaDiCaL 2.1.3 C++20 SAT driver used to discover the rectangular witnesses.
- `figures/`: [figures/diagnostic.png](figures/diagnostic.png) and [figures/generate_figure.py](figures/generate_figure.py) (Pillow 11.3+, 300 DPI).
- [SHA256SUMS](SHA256SUMS): SHA-256 checksums for all tracked files.

## Quick Verification

All verification scripts require only Python 3.9+ standard libraries (run from the repository root with assertions enabled):

```sh
# 1. Verify file integrity
shasum -a 256 -c SHA256SUMS

# 2. Run the full standalone verification suite (n = 5..25, 589,644 pairs + 28 witnesses + 10 negative controls)
python3 verification/verify_all.py

# 3. Verify all 28 archived witnesses and cross-check data/dead_end_ledger.csv
python3 verification/audit.py --check

# 4. Verify individual edge-coloring files directly
python3 verification/verify.py 9 9 8 witnesses/square9.edges
python3 verification/verify.py 5 13 8 witnesses/5x13_8_0_0.edges
```

To regenerate the diagnostic figure (requires Pillow and Arial or DejaVu Sans):

```sh
python3 figures/generate_figure.py
```

## Optional SAT Witness Search

No theorem or verification depends on re-running the SAT solver. To reproduce the SAT search for rectangular witnesses using CaDiCaL `rel-2.1.3`:

```sh
export CADICAL="$(mktemp -d)/cadical"
git clone --depth 1 --branch rel-2.1.3 https://github.com/arminbiere/cadical.git "$CADICAL"
(cd "$CADICAL" && ./configure -q && make -j4)
sh verification/build.sh
./verification/search 5 7 5 0 0 35000 > example_5x7.edges
python3 verification/verify.py 5 7 5 example_5x7.edges
```

Unsettled instances in the ledger ($7 \times 9$, $7 \times 11$, $5 \times 15$) hit conflict caps in unrestricted search; inversion-invariant UNSAT results rule out only simultaneous-negation invariance (which cannot admit a unique axial $2$-edge geodesic) and imply no global lower bound.

## License and Citation

Released under the [MIT License](LICENSE).

```bibtex
@misc{lyle2026rainbow_odd_tori,
  author       = {Lyle, Wayde},
  title        = {Exact Rainbow and Strong Rainbow Connection Numbers of Odd Square Tori and Four Odd Rectangular Tori},
  year         = {2026},
  howpublished = {\url{https://github.com/waydelyle/rainbow-connection-odd-tori}},
  note         = {ORCID: 0009-0002-3379-4540}
}
```
