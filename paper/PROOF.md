# A Diagonal Coloring for the Cartesian Square of an Odd Cycle

**Theorem.** For every integer $a \ge 2$, put $n = 2a + 1$. Then

$$rc(C_n \square C_n) = src(C_n \square C_n) = 2a = n - 1.$$

*Remark on $n = 3$.* The smallest odd square torus $C_3 \square C_3$ already satisfies $rc(C_3 \square C_3) = src(C_3 \square C_3) = 2 = D$ trivially: since $C_3 = K_3$ has $rc(C_3) = src(C_3) = 1$, subadditivity of strong rainbow connection under Cartesian products gives $src(C_3 \square C_3) \le src(C_3) + src(C_3) = 2$ (concretely, coloring all horizontal edges $0$ and all vertical edges $1$ is a strong rainbow $2$-coloring). By contrast, every odd cycle of length $n \ge 5$ satisfies $rc(C_n) = src(C_n) = (n + 1)/2 > \lfloor n/2 \rfloor$, which is why odd $n \ge 5$ ($a \ge 2$) is the non-trivial regime where the published upper bound $D + 1 = n$ exceeds the diameter $D = n - 1$, and where the lists $A, B$ of length $a - 1 \ge 1$ below are nonempty.

## Diameter Lower Bound and Definitions

The two cyclic distances add in the Cartesian product $C_m \square C_n$. Any path between two vertices must cover each projected cyclic distance, and concatenating two shortest arcs attains the sum. Hence the diameter of $C_n \square C_n$ ($n = 2a + 1$) is $D = 2a = n - 1$, which is a lower bound for both $rc(C_n \square C_n)$ and $src(C_n \square C_n)$. We construct a rainbow geodesic (a shortest path whose edge colors are pairwise distinct) for every pair of vertices using exactly $2a$ colors. Adjacent edges may share a color; only the edges within the selected geodesic must have pairwise distinct colors.

## Words and Levels

Use $2a$ distinct colors $A_0, \ldots, A_{a-2}, B_0, \ldots, B_{a-2}, Z, X$. Write $A, B$ for the two lists of length $a - 1$, write $A', B'$ for the lists with the last entry dropped (so $A', B'$ are empty when $a = 2$), and write $A_*, B_*$ for their last entries $A_{a-2}, B_{a-2}$ before deletion. Concatenate blocks to form two words of length $n = 2a + 1$, indexed from $0$:

$$H = A \ Z \ A' \ X \ A_* \ Z, \qquad V = B' \ X \ Z \ B_* \ B' \ Z \ B_*.$$

Explicitly:

- $H[0 \ldots a-2] = A_0 \ldots A_{a-2}$, $H[a-1] = Z$, $H[a \ldots 2a-3] = A_0 \ldots A_{a-3}$, $H[2a-2] = X$, $H[2a-1] = A_*$, $H[2a] = Z$.
- $V[0 \ldots a-3] = B_0 \ldots B_{a-3}$, $V[a-2] = X$, $V[a-1] = Z$, $V[a] = B_*$, $V[a+1 \ldots 2a-2] = B_0 \ldots B_{a-3}$, $V[2a-1] = Z$, $V[2a] = B_*$.

At $(x, y) \in \mathbb{Z}_n^2$, let $t = (x - y) \bmod n$. Color the horizontal edge $\{(x, y), (x+1, y)\}$ by $H[t]$ and the vertical edge $\{(x, y), (x, y-1)\}$ by $V[t]$. Because $n \ge 5$, this assigns each undirected edge exactly once. Both moves $(+1, 0)$ and $(0, -1)$ raise the level $t$ by $+1 \pmod n$; their reversals $(-1, 0)$ and $(0, +1)$ lower $t$ by $-1 \pmod n$ and read the same entries from the lower level. Integer intervals in the proof may wrap, and indices are reduced modulo $n$ only when reading a word.

In each word, every repeated color occurs twice with cyclic separations $a$ and $a + 1$:

- In $H$: $A_r$ ($0 \le r \le a - 3$) appears at $\{r, a + r\}$; $A_*$ appears at $\{a - 2, 2a - 1\}$; $Z$ appears at $\{a - 1, 2a\}$; $X$ appears once at $2a - 2$.
- In $V$: $B_r$ ($0 \le r \le a - 3$) appears at $\{r, a + 1 + r\}$; $B_*$ appears at $\{a, 2a\}$; $Z$ appears at $\{a - 1, 2a - 1\}$; $X$ appears once at $a - 2$.

Thus every cyclic block of at most $a$ consecutive entries in $H$ or $V$ is rainbow. The only colors common to both words are $X$ and $Z$. The two occurrences of $X$ across words are at $2a - 2$ (in $H$) and $a - 2$ (in $V$), separated by $a$ and $a + 1$, so no length-$a$ interval contains both. For $Z$, the positions are

$$H: \ a - 1, \ 2a, \qquad V: \ a - 1, \ 2a - 1.$$

For any pair of vertices, choose the shorter arc in each coordinate. The required step counts are each at most $a$. A single-coordinate move uses the cyclic block property directly. For two coordinates, either the two step directions change the level $t$ with the same sign, or they change $t$ with opposite signs.

## Lemma 1: Both Step Types Raise the Level

Reverse the endpoints if needed so both step types raise the level $t$ (that is, coordinate displacements $(+i, -j)$ with $1 \le i, j \le a$). Put $L = i + j \le 2a < n$. Any interleaving of $i$ horizontal steps and $j$ vertical steps traverses the same $L$ consecutive level indices $I = [t, t + L)$. It suffices to select one color per index in $I$, with $i$ selections from $H$ and $j = L - i$ selections from $V$, all pairwise distinct.

For each index $r \in \mathbb{Z}_n$, draw an auxiliary edge between the two offered colors $H[r]$ and $V[r]$. Selecting an endpoint means directing the edge toward it. Distinct colors correspond to every color vertex having indegree at most $1$. The edge at index $a - 1$ is a loop at $Z$ with either type ($H$ or $V$) available, consuming one unit of indegree at $Z$. The remaining $2a$ edges form a single simple cycle of length $2a$: starting at $Z$, visit $B_*$ (via index $2a$), then the pairs $A_r, B_r$ in order for $0 \le r \le a - 3$ (via indices $a + r$ and $r$), then $X$ (via $2a - 2$), then $A_*$ (via $a - 2$), and return to $Z$ (via $2a - 1$). When $a = 2$, $A'$ and $B'$ are empty and the $4$-cycle is $Z \text{--}(4)\text{--} B_* \text{--}(2)\text{--} X \text{--}(0)\text{--} A_* \text{--}(3)\text{--} Z$.

Keep only the edges indexed by $I$. Since $L \le 2a$, a full cycle is possible only when $L = 2a$ and the loop index $a - 1$ is omitted. In that case orient the cycle consistently in either direction. All $a - 1$ exclusive colors on each side are selected. Along the segment $B_{a-3} \text{--} X \text{--} A_* \text{--} Z \text{--} B_*$ (or $B_* \text{--} X \text{--} A_* \text{--} Z \text{--} B_*$ when $a = 2$), either orientation selects one of $X, Z$ via $H$ and the other via $V$, giving $i = j = a$.

Otherwise, the retained edges decompose into vertex-disjoint paths, at most one of which carries the loop at $Z$. Orient each loopless path away from a chosen unused root; if a path carries the loop, root it at $Z$ and direct the loop into $Z$ as either $H$ or $V$. On each loopless path, shifting the root by one edge reverses one edge and changes the number of $H$ choices by at most $1$. Flipping the label of the loop between $H$ and $V$ also changes the number of $H$ choices by $1$. Hence any two such orientations can be linked by steps that change the $H$-count by $0$ or $\pm 1$, so every intermediate integer $H$-count is attainable.

If $L \le a$, selecting all $H$ (count $L$) or all $V$ (count $0$) is valid by the cyclic block property. Each such all-one-type selection has indegree at most $1$ everywhere, so on every path component it points away from its unique unused vertex (or away from $Z$ on a loop component). Discrete interpolation between $0$ and $L$ attains every $i \in [1, L - 1]$.

If $L > a$, the omitted indices form a cyclic gap of length $n - L \le a$. Because each exclusive color in $A$ or $B$ has separations $a$ and $a + 1$, every exclusive color retains at least one incident edge in $I$. To obtain at least $a$ horizontal choices:

- If the loop at $a - 1$ is present in $I$, label it $H$ and root its path at $Z$.
- If the loop at $a - 1$ is absent from $I$, then both indices $2a - 1$ and $2a$ lie in $I$, since each is at cyclic distance $a$ from $a - 1$. Root the path containing $Z$ at $B_*$; this directs the edge at index $2a$ toward $Z$, which is an $H$ choice.
- Root every other nonempty path at a vertex outside the exclusive $A$ list (such a vertex exists because every edge has a $V$-endpoint).

This orientation selects all $a - 1$ exclusive $A$ colors together with $Z$ as $H$, giving at least $a$ horizontal choices. Symmetrically, to obtain at least $a$ vertical choices, label the loop $V$ when present, otherwise root the path containing $Z$ at $A_*$ (selecting $Z$ via index $2a - 1$), and root every other nonempty path outside the exclusive $B$ list. This gives at least $a$ vertical choices, hence at most $L - a$ horizontal choices. Since $L - a \le i \le a$, discrete interpolation completes Lemma 1.

## Lemma 2: The Level Rises and Falls

Reverse the endpoints if needed so both coordinates move positively (that is, coordinate displacements $(+i, +j)$ with $1 \le i, j \le a$). Let the shorter step count be $s = \min(i, j)$ and the longer be $l = \max(i, j)$, so $1 \le s \le l \le a$. Choose the sign of the level so that the shorter step type raises it. Call its word $U$ and the descending step type's word $W$, both indexed at the lower end of each level edge. Either $(U, W) = (H, V)$ (when $i \le j$, using level $+t$) or, after reflecting the level coordinate $t \mapsto -t$ (when $j < i$), $(U[r], W[r]) = (V[-1 - r], H[-1 - r])$. The cyclic separation properties persist under reflection. In both conventions, the two $Z$ positions of $U$ consist of a common position $p$ and a second position $q \equiv p + a + 1 \pmod n$, while the $Z$ positions of $W$ are $p$ and $q - 1 \pmod n$:

- For $(U, W) = (H, V)$: $p = a - 1$, $q = 2a \equiv p + a + 1 \pmod n$, and $W$ has $Z$ at $a - 1 = p$ and $2a - 1 = q - 1$.
- For $(U[r], W[r]) = (V[-1 - r], H[-1 - r])$: $U$ has $Z$ at $a + 1$ and $1$ (so $p = a + 1$, $q = 1 \equiv (a + 1) + (a + 1) \pmod{2a + 1}$), while $W$ has $Z$ at $a + 1 = p$ and $0 = q - 1$.

Starting at level $t$, take $b$ steps up (word $U$), then $l$ steps down (word $W$), then $s - b$ steps up (word $U$), where $0 \le b \le s$. The descending indices form the interval $J = [t + b - l, t + b)$ of length $l \le a$. The ascending indices form its two disjoint end pieces $I_L = [t + b - l, t + s - l)$ and $I_R = [t, t + b)$, since $t + b - l \le t + s - l \le t \le t + b$. Because $|J| = l \le a$, neither $U$ nor $W$ repeats a color internally, and $X$ (whose occurrences across $U$ and $W$ are at cyclic distance $a$) cannot collide inside $J$. It remains to avoid repeating $Z$.

Consider the two candidate ascending blocks $B_0 = [t - l, t - l + s)$ and $B_s = [t, t + s)$. If $B_0$ contains no $U$-occurrence of $Z$, set $b = 0$; if $B_s$ contains no $U$-occurrence of $Z$, set $b = s$. In either case $U$ does not use $Z$, so $Z$ appears at most once (from $W$).

Otherwise, both $B_0$ and $B_s$ contain unique $U$-occurrences of $Z$; call them $x \in B_0$ and $y \in B_s$ as integers, with $0 < y - x < s + l \le 2a < n$. Hence $x \not\equiv y \pmod n$, so their separation satisfies $y - x \ge a$. Set $b = y - t \in [0, s - 1]$. Then $I_R = [t, y)$ excludes $y$, and $I_L = [y - l, t + s - l)$ begins at $y - l \ge y - a \ge x$. Thus $x \notin I_L$ unless equality holds: $y - x = l = a$. In that equality case, $x \equiv q \pmod n$ and $y \equiv p \pmod n$ (because $p - q \equiv a \pmod n$ while $q - p \equiv a + 1 \pmod n$). Consequently, the descending interval $J = [x, y) = [q, q + a)$ contains neither $q - 1 \equiv q + 2a \pmod n$ nor $p \equiv q + a \pmod n$, so $W$ does not use $Z$. Thus $Z$ is used at most once, completing Lemma 2.

Every constructed route uses precisely the two shorter cyclic arc lengths, so it is a rainbow geodesic. This proves the theorem for all odd $n \ge 5$ independently of any finite computation.

## Numerical Conventions and Consequences

The verification scripts and archived edge files encode the $2a$ colors as $A_r = r$ ($0 \le r \le a - 2$), $Z = a - 1$, $B_r = a + r$ ($0 \le r \le a - 2$), and $X = 2a - 1$. The standalone verifier (`verification/verify_all.py`) checks both the constructive routing lemmas and independent all-pairs geodesic rainbow connectivity through $n = 25$ ($589{,}644$ unordered pairs across $n = 5, 7, \ldots, 25$).

**Corollary.** The equality $rc(G) = src(G) = \operatorname{diam}(G)$ holds for any Cartesian product $G$ of odd square tori $C_n \square C_n$ ($n \ge 3$ odd) and even cycles $C_{2b}$ ($b \ge 2$).

*Proof.* Assign disjoint color palettes to the factors, using the diagonal coloring above on each odd square block $C_n \square C_n$ ($n \ge 5$), the $2$-coloring on $C_3 \square C_3$, and the cyclic word $0, 1, \ldots, b - 1$ repeated twice on each even cycle $C_{2b}$. Concatenating rainbow geodesics across factors yields a rainbow geodesic in the product with total palette size equal to the sum of factor diameters, which equals $\operatorname{diam}(G)$.

No general theorem is claimed here for all pairs of unequal odd cycles $C_m \square C_n$ ($m \ne n$ odd, $m, n \ge 5$), where four exact cases ($C_5 \square C_7$, $C_5 \square C_9$, $C_5 \square C_{11}$, $C_5 \square C_{13}$) are established by verified explicit edge colorings.
