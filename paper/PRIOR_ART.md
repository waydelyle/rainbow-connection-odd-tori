# Prior Art, Comparators, and Literature-Search Scope

This document records the published bounds used as comparators for the rainbow connection number $rc(G)$ and strong rainbow connection number $src(G)$ of Cartesian products of cycles $C_m \square C_n$, along with explicit caveats on partially accessible or unread papers and the boundaries of the literature search.

## Definitions and Notation

All graphs are simple and undirected. For integers $m, n \ge 3$, the torus (toroidal mesh) $C_m \square C_n$ is the Cartesian product of the $m$-cycle and $n$-cycle, with $mn$ vertices, $2mn$ edges, and diameter

$$D = \operatorname{diam}(C_m \square C_n) = \lfloor m/2 \rfloor + \lfloor n/2 \rfloor.$$

For odd $m, n \ge 5$, $D = (m + n)/2 - 1$, so $(m + n)/2 = D + 1$.

An edge coloring (not necessarily proper) is a *rainbow coloring* if every pair of vertices is joined by a path whose edges have pairwise distinct colors, and a *strong rainbow coloring* if every pair is joined by a *shortest* path (geodesic) with pairwise distinct edge colors. The minimum numbers of colors are $rc(G)$ and $src(G)$, satisfying

$$D \le rc(G) \le src(G).$$

No claim is made here regarding the proper connection number $pc(G)$ or proper (strong) rainbow connection numbers $prc(G), psrc(G)$.

## Published Comparators

| Graph family | Published statement | Primary source |
| --- | --- | --- |
| Cartesian product of $r$ cycles, $\mu$ even ($0 \le \mu \le \lfloor r/2 \rfloor$); for $r = 2, \mu = 0$ (two odd cycles $m, n \ge 5$) | $src(C_m \square C_n) \le \frac{m + n}{2} = D + 1$ (and hence $rc(C_m \square C_n) \le D + 1$) | Y. Wei, M. Xu, and K. Wang, *Strong rainbow connection numbers of toroidal meshes*, [arXiv:1702.07986](https://arxiv.org/abs/1702.07986) (2017); *Discrete Mathematics, Algorithms and Applications* 10(3) (2018), Theorem 1.2, DOI [10.1142/S1793830918500398](https://doi.org/10.1142/S1793830918500398). |
| Two odd cycles $m, n \ge 5$ (for $rc$); opposite parity ($m$ odd, $n$ even) | $rc(C_m \square C_n) \le \frac{m + n}{2} = D + 1$ for both odd; exact $rc = D$ for opposite parity | G. Rocha and S. M. de Almeida (2017), *Rainbow connection number of toroidal grids*, [ETC / SBC 2017](https://sol.sbc.org.br/index.php/etc/article/view/3184). Later: G. Rocha (2020), M.Sc. thesis, Theorem 3.16; G. Rocha, S. M. de Almeida, and L. M. Zatesko (2022), *Discrete Applied Mathematics*, Theorem 15, DOI [10.1016/j.dam.2021.04.017](https://doi.org/10.1016/j.dam.2021.04.017). |
| Cartesian product of cycles (earlier baseline) | $\lfloor m/2 \rfloor + \lfloor n/2 \rfloor \le rc(C_m \square C_n) \le src(C_m \square C_n) \le \lceil m/2 \rceil + \lceil n/2 \rceil$ (equals $D + 2$ for two odd cycles $\ge 5$; exact when both cycles are even) | H. Li, X. Li, and S. Liu (2011), *Rainbow connection of graphs with diameter 2* / *Rainbow connection number of graph power and graph products*, [arXiv:1011.0827](https://arxiv.org/abs/1011.0827), Corollary 2. |
| Products of paths, cycles, and complete graphs with at most one odd cycle | $rc = src = D$, explicitly excluding products containing two odd cycles | Liang (2012), workshop abstract, [Book of Abstracts, p. 24](https://www-math.nsysu.edu.tw/~comb/2012/documents/Book1.pdf#page=31). |
| General Cartesian product of nontrivial graphs | $r \le rc(G \square H) \le 2r$, where $r$ is the radius (equals $2D$ on odd tori) | M. Basavaraju, L. S. Chandran, D. Rajendraprasad, and A. Ramaswamy (2011), [arXiv:1104.4190](https://arxiv.org/abs/1104.4190). |
| Surveys on rainbow connection | Subadditivity ($rc(G \square H) \le rc(G) + rc(H)$) gives equality when every factor satisfies $rc = \operatorname{diam}$; open problem to characterize graphs with $rc = \operatorname{diam}$ | X. Li, Y. Shi, and Y. Sun (2013), *Rainbow connections of graphs: A survey*; X. Li and Y. Sun (2017), *An updated survey on rainbow connections of graphs: A dynamic survey*, [TAG 2017](https://digitalcommons.georgiasouthern.edu/tag/vol0/iss1/3/). |

### Key Consequences of the Comparator Baseline

1. **Both $rc$ and $src$ share the $D + 1$ published baseline.** Wei, Xu, and Wang (2017/2018, Theorem 1.2) prove for $r$ cycles of which $\mu$ are even ($0 \le \mu \le \lfloor r/2 \rfloor$):
   $$src(C_{n_1} \square \cdots \square C_{n_r}) \le \left\lceil \frac{n_1 + \cdots + n_r - \mu}{2} \right\rceil.$$
   Setting $r = 2, \mu = 0$ (two odd cycles $m, n \ge 5$) yields $src(C_m \square C_n) \le (m + n)/2 = D + 1$, and because $rc \le src$, it also yields $rc(C_m \square C_n) \le D + 1$.
2. **One-color improvement for each parameter.** Establishing $rc(C_n \square C_n) = src(C_n \square C_n) = n - 1 = D$ for all odd $n \ge 5$ (and $rc = src = D$ for $C_5 \square C_7, C_5 \square C_9, C_5 \square C_{11}, C_5 \square C_{13}$) closes the remaining **one-color gap** between the diameter lower bound $D$ and the $D + 1$ upper bound, saving **one color for each parameter** ($rc$ and $src$).
3. **Previous refutation of the sum-of-ceilings tightness.** Because Wei, Xu, and Wang (2017/2018) already improved the sum-of-ceilings bound $\lceil m/2 \rceil + \lceil n/2 \rceil = D + 2$ of Li, Li, and Liu (2011) down to $D + 1$, showing that the sum of ceilings is not exact for odd tori is credited to Wei, Xu, and Wang (and Rocha and Almeida for $rc$), not to the present work.
4. **Trivial base case $C_3 \square C_3$.** Because $C_3 = K_3$ has $rc(C_3) = src(C_3) = 1 = \lfloor 3/2 \rfloor$, subadditivity gives $rc(C_3 \square C_3) = src(C_3 \square C_3) = 2 = D$ immediately. The non-trivial odd-cycle regime is $m, n \ge 5$, where every odd cycle factor satisfies $rc(C_k) = src(C_k) = (k + 1)/2 = \lfloor k/2 \rfloor + 1$.

## Unread and Partially Accessible Torus Papers (Mandatory Caveat)

Two published papers directly study the strong rainbow connection number of two-dimensional torus networks $T(m, n) \cong C_m \square C_n$, and their full texts could not be retrieved or verified through normal public access channels:

1. **I. Annammal Arputhamary and M. Helda Mercy (2015)**, *"Strong Rainbow Edge Colouring of Some Interconnection Networks"*, *Procedia Computer Science*, Vol. 57, pp. 338-347, DOI [10.1016/j.procs.2015.07.348](https://doi.org/10.1016/j.procs.2015.07.348).
   - **What is established from public abstracts and indexed summaries:** The paper treats strong rainbow edge coloring of butterfly, Benes, and torus networks $T(m, n)$, including a theorem statement for torus networks with $m > 3$ and $n > 3$ and a coloring scheme referencing a "$+1$" color term in indexed snippets.
   - **What remains unverified:** Full text was not accessible through normal public channels. The exact odd-by-odd formula, whether it is stated as an upper bound or an exact equality, and its proof were not read.
   - **Why this matters:** If that paper claims an exact value strictly greater than $D$ (such as $D + 1$ or $D + 2$) for odd-by-odd tori, then the constructive witnesses here (starting with the $4$-coloring of $C_5 \square C_5$) refute that equality; conversely, if it already proves $src = D$ for odd square tori, then that statement would predate the present proof. Readers should check the full text directly before drawing unqualified priority conclusions.

2. **Dinda Anisa' Nur Fadlilah and I Ketut Budayasa (2022)**, *"Bilangan Keterhubungan Pelangi Kuat Graf Kupu-Kupu, Benes, dan Torus"* (*Strong Rainbow Connection Numbers of Butterfly, Benes, and Torus Graphs*), *MATHunesa: Jurnal Ilmiah Matematika*, Vol. 10, No. 1, pp. 208-217, DOI [10.26740/mathunesa.v10n1.p208-217](https://doi.org/10.26740/mathunesa.v10n1.p208-217).
   - **What is established from public abstracts and indexed summaries:** The paper studies $src$ for butterfly, Benes, and torus graphs $T(m, n)$ by parity of $m$ and $n$ (involving expressions of the form $(m + n)/2$ and ceiling/floor adjustments).
   - **What remains unverified:** The full PDF was not directly accessible through normal public retrieval during final verification. Whether its odd-by-odd statement is an upper bound (such as $(m + n)/2 + 1 = D + 2$) or an exact equality could not be directly verified from the full text.

Additional related papers where only abstracts, previews, or metadata were inspected include:

- G. Rocha, S. M. de Almeida, and L. M. Zatesko (2022), *Discrete Applied Mathematics*, DOI [10.1016/j.dam.2021.04.017](https://doi.org/10.1016/j.dam.2021.04.017) (publisher preview confirms Theorem 15 treats the odd case; the $rc \le (m + n)/2$ bound is independently confirmed from the Rocha and Almeida 2017 abstract).
- T. Gologranc, G. Mekis, and I. Peterin (2014), *Graphs and Combinatorics*, DOI [10.1007/s00373-013-1295-y](https://doi.org/10.1007/s00373-013-1295-y) (direct, strong, and lexicographic products; full text not read).
- S. Klavzar and G. Mekis (2012), *Discussiones Mathematicae Graph Theory*, DOI [10.7151/dmgt.1644](https://doi.org/10.7151/dmgt.1644) (Cartesian products and hypercube subgraphs; full text not read).
- Y. Sun (2015), *Double-loop networks*, DOI [10.1007/978-3-319-08377-3_12](https://doi.org/10.1007/978-3-319-08377-3_12) (relevant because $C_m \square C_n$ with $\gcd(m, n) = 1$ is a double-loop network; abstract covers other subfamilies; full text not read).

## Search Coverage and Priority Statement

Public metadata and full-text searches were conducted across arXiv, Crossref, zbMATH, Semantic Scholar, HAL, Zenodo, OEIS, GitHub, and multilingual web indices (English, Portuguese, Indonesian, and Chinese terminology). No publicly accessible work establishing $rc(C_n \square C_n) = n - 1$ or $src(C_n \square C_n) = n - 1$ for odd $n \ge 5$, or $rc = src = D$ for $C_5 \square C_n$ ($n \in \{7, 9, 11, 13\}$), was located.

Because paywalled full texts (including the two torus papers noted above), unindexed theses, non-English regional journals, and concurrent unpublished manuscripts remain outside the reach of public metadata searches, **worldwide priority remains unconfirmed**. All upper-bound columns in `data/dead_end_ledger.csv` and `README.md` refer specifically to the cited publications above.
