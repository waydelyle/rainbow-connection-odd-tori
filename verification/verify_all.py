"""Comprehensive standalone verification suite for rainbow-connection-odd-tori.

Verifies:
1. All 11 odd square tori n = 5, 7, ..., 25 (589,644 unordered pairs) directly
   from the constructive formula and routing lemmas in paper/PROOF.md, checking
   every explicit geodesic path against the raw edge-colored graph (certifying
   rc = src = n - 1 = D) and cross-checking witnesses/square5..square21.edges
   edge-for-edge, plus zero-formula exhaustive DAG DP verification.
2. C_3 [] C_3 trivial base case (rc = src = 2 = D, all 36 unordered pairs).
3. All 4 odd rectangular tori SAT witnesses (5x7, 5x9, 5x11, 5x13) via
   exhaustive zero-formula shortest-path DAG DP over all ordered pairs.
4. All remaining archived positive witnesses (SAT odd squares, mixed-parity
   tori, even calibration controls) and the intentional negative control
   (witnesses/corrupt.edges).
5. 10 hostile negative controls (structural mutations, extra color above D,
   negative color, single-edge color corruption on square and rectangular tori,
   sub-diameter palettes, and an exact RC=PASS / SRC=FAIL separation control).
6. Post-semantic release integrity (inventory, .git checks, closed-schema
   .zenodo.json with ORCID checksum, PNG structure, pinned digests, SHA256SUMS).

Run from the repository root:
    python3 verification/verify_all.py
"""
import sys

sys.dont_write_bytecode = True

from collections import deque
import os

_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if _SCRIPT_DIR not in sys.path:
    sys.path.insert(0, _SCRIPT_DIR)

from formula import diagonal_edges, diagonal_words
from integrity import (
    decode_strict_utf8_lf,
    get_repo_root,
    parse_strict_int,
    read_repo_file_bytes,
    require,
    require_int,
    split_lf_lines,
    verify_release_integrity,
)
from verify import parse_coloring, verify_rc_graph, verify_src_graph

ROOT = get_repo_root(__file__)


def shortest_delta(src, dst, mod):
    """Signed shortest cyclic displacement in [-floor(mod/2), floor(mod/2)]."""
    require_int(src, "src")
    require_int(dst, "dst")
    require_int(mod, "mod", min_val=1)
    d = (dst - src) % mod
    if d > mod // 2:
        d -= mod
    return d


def constructive_route_lemma1(a, t0, i_steps, j_steps, h_word, v_word):
    """Constructive Lemma 1 orientation on the auxiliary cycle/paths for (+i, -j).

    Returns a list of length L = i_steps + j_steps of 'H' or 'V' choices at
    consecutive levels t0, t0+1, ..., t0+L-1 (mod n) using L distinct colors.
    """
    require_int(a, "a", min_val=2)
    require_int(t0, "t0", min_val=0)
    require_int(i_steps, "i_steps", min_val=0)
    require_int(j_steps, "j_steps", min_val=0)
    n = 2 * a + 1
    z_col = a - 1
    length = i_steps + j_steps
    indices = [(t0 + r) % n for r in range(length)]
    idx_set = set(indices)

    # Build auxiliary graph on the 2a color vertices.
    # Each non-loop index r connects H[r] and V[r]. Index a-1 is the loop at Z.
    has_loop = (a - 1) in idx_set
    adj = {c: [] for c in range(2 * a)}
    for r in indices:
        if r == a - 1:
            continue
        u, w = h_word[r], v_word[r]
        adj[u].append((w, r))
        adj[w].append((u, r))

    # Case 1: Full 2a-cycle (length == 2a and loop absent -> i == j == a).
    if length == 2 * a and not has_loop:
        require(i_steps == a and j_steps == a, "Full cycle requires i_steps == j_steps == a")
        # Orient the 2a-cycle consistently starting from Z.
        choice = {}
        cur = z_col
        prev_r = -1
        for _ in range(2 * a):
            for nxt, r in adj[cur]:
                if r != prev_r:
                    choice[r] = "H" if h_word[r] == nxt else "V"
                    prev_r = r
                    cur = nxt
                    break
        seq = [choice[r] for r in indices]
        require(seq.count("H") == i_steps, "Full cycle H-step count mismatch")
        return seq

    # Case 2: Vertex-disjoint paths (at most one containing Z with optional loop).
    visited = set()
    components = []  # list of (verts_ordered, edges_ordered, is_loop_comp)
    for c in range(2 * a):
        if c in visited:
            continue
        if not adj[c] and not (c == z_col and has_loop):
            continue
        # Find path vertices via BFS.
        comp_verts = []
        q = deque([c])
        visited.add(c)
        while q:
            u = q.popleft()
            comp_verts.append(u)
            for w, _ in adj[u]:
                if w not in visited:
                    visited.add(w)
                    q.append(w)
        # Order vertices along the path from an endpoint (degree <= 1).
        endpoints = [u for u in comp_verts if len(adj[u]) <= 1]
        require(len(endpoints) >= 1, "Component missing path endpoint")
        start = endpoints[0]
        ordered_v = [start]
        ordered_e = []
        prev_r = -1
        cur = start
        while True:
            moved = False
            for nxt, r in adj[cur]:
                if r != prev_r:
                    ordered_v.append(nxt)
                    ordered_e.append(r)
                    prev_r = r
                    cur = nxt
                    moved = True
                    break
            if not moved:
                break
        is_loop_comp = has_loop and (z_col in ordered_v)
        components.append((ordered_v, ordered_e, is_loop_comp))

    def orient_path(ordered_v, ordered_e, root_pos):
        """Orient path away from ordered_v[root_pos]; return (choice_dict, h_count)."""
        ch = {}
        h_cnt = 0
        # Left of root_pos: edge k connects ordered_v[k] and ordered_v[k+1], direct toward ordered_v[k].
        for k in range(root_pos - 1, -1, -1):
            r = ordered_e[k]
            target = ordered_v[k]
            c_type = "H" if h_word[r] == target else "V"
            ch[r] = c_type
            if c_type == "H":
                h_cnt += 1
        # Right of root_pos: direct toward ordered_v[k+1].
        for k in range(root_pos, len(ordered_e)):
            r = ordered_e[k]
            target = ordered_v[k + 1]
            c_type = "H" if h_word[r] == target else "V"
            ch[r] = c_type
            if c_type == "H":
                h_cnt += 1
        return ch, h_cnt

    # For each component, enumerate attainable root positions (or loop labels).
    # Shifting root_pos by +/-1 changes h_cnt by at most 1; so we can pick a
    # minimum-H and maximum-H root for each component and step smoothly to i_steps.
    comp_states = []
    min_h = 0
    max_h = 0
    for ordered_v, ordered_e, is_loop_comp in components:
        if is_loop_comp:
            z_pos = ordered_v.index(z_col)
            base_ch, base_h = orient_path(ordered_v, ordered_e, z_pos)
            # Loop can be 'V' (+0 H) or 'H' (+1 H).
            options = [
                (base_h, {**base_ch, a - 1: "V"}),
                (base_h + 1, {**base_ch, a - 1: "H"}),
            ]
            lo_idx, hi_idx = 0, 1
        else:
            options = [orient_path(ordered_v, ordered_e, pos)[::-1] for pos in range(len(ordered_v))]
            lo_idx = min(range(len(options)), key=lambda idx: options[idx][0])
            hi_idx = max(range(len(options)), key=lambda idx: options[idx][0])
        min_h += options[lo_idx][0]
        max_h += options[hi_idx][0]
        comp_states.append((options, lo_idx, hi_idx))

    if not (min_h <= i_steps <= max_h):
        raise ValueError(f"Target {i_steps} outside [{min_h}, {max_h}]")

    # Walk component indices one by one from lo_idx toward hi_idx until sum == i_steps.
    chosen_idx = [lo for _, lo, _ in comp_states]
    cur_h = min_h
    for ci, (options, lo, hi) in enumerate(comp_states):
        if cur_h == i_steps:
            break
        step = 1 if hi >= lo else -1
        pos = lo
        while pos != hi and cur_h != i_steps:
            nxt_pos = pos + step
            delta = options[nxt_pos][0] - options[pos][0]
            pos = nxt_pos
            cur_h += delta
            chosen_idx[ci] = pos
            if cur_h == i_steps:
                break

    require(cur_h == i_steps, "Lemma 1 orientation failed to hit target H count")
    choice = {}
    for (options, _, _), idx in zip(comp_states, chosen_idx):
        choice.update(options[idx][1])
    return [choice[r] for r in indices]


def constructive_geodesic_square(a, u, v, h_word, v_word):
    """Return an explicit rainbow geodesic [v_0=u, ..., v_d=v] from paper/PROOF.md."""
    require_int(a, "a", min_val=2)
    require_int(u, "u", min_val=0)
    require_int(v, "v", min_val=0)
    n = 2 * a + 1
    z_col = a - 1
    ux, uy = divmod(u, n)
    vx, vy = divmod(v, n)
    dx = shortest_delta(ux, vx, n)
    dy = shortest_delta(uy, vy, n)

    # Single-coordinate move: direct shortest arc.
    if dx == 0 or dy == 0:
        path = [u]
        cx, cy = ux, uy
        sx = 1 if dx > 0 else (-1 if dx < 0 else 0)
        sy = 1 if dy > 0 else (-1 if dy < 0 else 0)
        for _ in range(abs(dx) + abs(dy)):
            cx = (cx + sx) % n
            cy = (cy + sy) % n
            path.append(cx * n + cy)
        return path

    # Same level-change sign: (+x, -y) raises t, (-x, +y) lowers t.
    if (dx > 0 and dy < 0) or (dx < 0 and dy > 0):
        reversed_endpoints = dx < 0
        sx, sy = (vx, vy) if reversed_endpoints else (ux, uy)
        i_steps = abs(dx)
        j_steps = abs(dy)
        t0 = (sx - sy) % n
        moves = constructive_route_lemma1(a, t0, i_steps, j_steps, h_word, v_word)
        cx, cy = sx, sy
        path = [cx * n + cy]
        for mv in moves:
            if mv == "H":
                cx = (cx + 1) % n
            else:
                cy = (cy - 1) % n
            path.append(cx * n + cy)
        if reversed_endpoints:
            path.reverse()
        return path

    # Opposite level-change sign: (+x, +y) or (-x, -y).
    # Reverse endpoints if needed so both coordinates move positively.
    reversed_endpoints = dx < 0
    sx, sy = (vx, vy) if reversed_endpoints else (ux, uy)
    i_steps = abs(dx)
    j_steps = abs(dy)
    cx, cy = sx, sy
    path = [cx * n + cy]

    if i_steps <= j_steps:
        # Shorter step is +x (raises t via H), longer is +y (lowers t via V).
        s_cnt, l_cnt = i_steps, j_steps
        t = (sx - sy) % n
        u_word = h_word
        left = [r for r in range(t - l_cnt, t - l_cnt + s_cnt) if u_word[r % n] == z_col]
        right = [r for r in range(t, t + s_cnt) if u_word[r % n] == z_col]
        if not left:
            b = 0
        elif not right:
            b = s_cnt
        else:
            b = right[0] - t
        for _ in range(b):
            cx = (cx + 1) % n
            path.append(cx * n + cy)
        for _ in range(l_cnt):
            cy = (cy + 1) % n
            path.append(cx * n + cy)
        for _ in range(s_cnt - b):
            cx = (cx + 1) % n
            path.append(cx * n + cy)
    else:
        # Shorter step is +y (raises reflected level t' = -t = y - x via U[r] = V[-1 - r]).
        s_cnt, l_cnt = j_steps, i_steps
        t_ref = (sy - sx) % n
        u_word = v_word[::-1]
        left = [r for r in range(t_ref - l_cnt, t_ref - l_cnt + s_cnt) if u_word[r % n] == z_col]
        right = [r for r in range(t_ref, t_ref + s_cnt) if u_word[r % n] == z_col]
        if not left:
            b = 0
        elif not right:
            b = s_cnt
        else:
            b = right[0] - t_ref
        for _ in range(b):
            cy = (cy + 1) % n
            path.append(cx * n + cy)
        for _ in range(l_cnt):
            cx = (cx + 1) % n
            path.append(cx * n + cy)
        for _ in range(s_cnt - b):
            cy = (cy + 1) % n
            path.append(cx * n + cy)

    if reversed_endpoints:
        path.reverse()
    return path


def _read_witness_lines(repo_root, fname, bytes_cache):
    rel = f"witnesses/{fname}"
    raw = read_repo_file_bytes(repo_root, rel, bytes_cache=bytes_cache)
    text = decode_strict_utf8_lf(raw, require_trailing_lf=True, ascii_only=True, label=rel)
    return split_lf_lines(text, label=rel)


def verify_odd_squares(repo_root=ROOT, bytes_cache=None):
    print("=== 1. Odd Square Tori n = 5, 7, ..., 25 (Constructive + Zero-Formula Checks) ===")
    total_pairs = 0
    for a in range(2, 13):
        n = 2 * a + 1
        d = n - 1
        h_word, v_word = diagonal_words(a)
        edges = diagonal_edges(a)
        lines = [f"{u} {v} {c}" for u, v, c in edges]

        # Parse strictly via independent parser and build raw undirected edge->color map.
        graph = parse_coloring(n, n, d, lines)
        edge_color = {}
        for u, v, c in edges:
            edge_color[(u, v)] = c
            edge_color[(v, u)] = c

        # Cross-check against archived witness file for n <= 21.
        archive_tag = "beyond-archive"
        if n <= 21:
            fname = f"square{n}.edges"
            archived_lines = _read_witness_lines(repo_root, fname, bytes_cache)
            require(archived_lines == lines, f"Mismatch on witnesses/{fname}")
            archive_tag = f"matches {fname}"

        # Verify explicit rainbow geodesic for 100% of unordered pairs {u, v}.
        size = n * n
        pairs_checked = 0
        for u in range(size):
            ux, uy = divmod(u, n)
            for v in range(u + 1, size):
                vx, vy = divmod(v, n)
                dist = min(abs(ux - vx), n - abs(ux - vx)) + min(abs(uy - vy), n - abs(uy - vy))
                path = constructive_geodesic_square(a, u, v, h_word, v_word)
                if path[0] != u or path[-1] != v:
                    raise ValueError(f"Bad endpoints for {u}->{v}")
                if len(path) - 1 != dist:
                    raise ValueError(f"Non-geodesic path for {u}->{v}: {len(path) - 1} != {dist}")
                used_mask = 0
                for p, q in zip(path, path[1:]):
                    c = edge_color.get((p, q))
                    if c is None or not (0 <= c < d):
                        raise ValueError(f"Non-edge or bad color ({p},{q})")
                    bit = 1 << c
                    if used_mask & bit:
                        raise ValueError(f"Repeated color {c} on {u}->{v} (n={n})")
                    used_mask |= bit
                pairs_checked += 1

        require(pairs_checked == size * (size - 1) // 2, "Pair count mismatch")
        total_pairs += pairs_checked

        # Also run independent zero-formula shortest-path DAG DP for n <= 19.
        dag_tag = "constructive-certificate"
        if n <= 19:
            msg = verify_src_graph(n, n, d, graph)
            require(f"colors={d}/{d} D={d}" in msg, "Zero-formula DAG DP verification failed")
            dag_tag = "constructive + zero-formula DAG DP"
        print(
            f"PASS C_{n} [] C_{n}: V={size} E={2 * size} k=D={d} "
            f"pairs={pairs_checked:,} ({archive_tag}; {dag_tag})"
        )

    if total_pairs != 589644:
        raise ValueError(f"Expected 589,644 pairs, got {total_pairs}")
    print(f"TOTAL ODD SQUARE UNORDERED PAIRS VERIFIED (n=5..25): {total_pairs:,}\n")


def verify_c3_base_case():
    print("=== 2. Trivial Base Case C_3 [] C_3 (rc = src = 2 = D) ===")
    lines = []
    for x in range(3):
        for y in range(3):
            s = x * 3 + y
            hx = ((x + 1) % 3) * 3 + y
            vy = x * 3 + (y + 1) % 3
            lines.append(f"{min(s, hx)} {max(s, hx)} 0")
            lines.append(f"{min(s, vy)} {max(s, vy)} 1")
    graph = parse_coloring(3, 3, 2, lines)
    src_msg = verify_src_graph(3, 3, 2, graph)
    rc_msg = verify_rc_graph(3, 3, 2, graph)
    require("colors=2/2 D=2 ordered=72 pairs=36" in src_msg, "C_3 [] C_3 base case failed")
    print(f"{src_msg} | {rc_msg}\n")


def verify_archived_witnesses(repo_root=ROOT, bytes_cache=None):
    print("=== 3. Four Odd Rectangular Tori & All Remaining Archived Witnesses ===")
    rect_specs = [
        (5, 7, 5, "5x7_5_0_0.edges"),
        (5, 9, 6, "5x9_6_0_0.edges"),
        (5, 11, 7, "5x11_7_0_0.edges"),
        (5, 13, 8, "5x13_8_0_0.edges"),
    ]
    rect_pairs = 0
    for m, n, k, fname in rect_specs:
        graph = parse_coloring(m, n, k, _read_witness_lines(repo_root, fname, bytes_cache))
        msg = verify_src_graph(m, n, k, graph)
        require(f"colors={k}/{k} D={k}" in msg, f"Odd rectangular witness failed: {fname}")
        rect_pairs += (m * n) * (m * n - 1) // 2
        print(f"ODD RECT {fname}: {msg}")
    require(rect_pairs == 5150, "Odd rectangular pair total mismatch")

    other_pos = [
        (5, 5, 4, "5x5_4_1_1.edges"),
        (7, 7, 6, "7x7_6_1_1.edges"),
        (9, 9, 8, "9x9_8_1_1.edges"),
        (11, 11, 10, "11x11_10_1_1.edges"),
        (5, 4, 4, "5x4_4_0_0.edges"),
        (5, 6, 5, "5x6_5_0_0.edges"),
        (7, 4, 5, "7x4_5_0_0.edges"),
        (7, 6, 6, "7x6_6_0_0.edges"),
        (7, 8, 7, "7x8_7_0_0.edges"),
        (9, 4, 6, "9x4_6_0_0.edges"),
        (9, 6, 7, "9x6_7_0_0.edges"),
        (4, 4, 4, "control.edges"),
        (4, 4, 4, "redundant.edges"),
        (6, 6, 6, "six.edges"),
        (21, 21, 20, "square21.edges"),
    ]
    for m, n, k, fname in other_pos:
        graph = parse_coloring(m, n, k, _read_witness_lines(repo_root, fname, bytes_cache))
        msg = verify_src_graph(m, n, k, graph)
        require(f"colors={k}/{k} D={k}" in msg, f"Archived witness failed: {fname}")
        print(f"ARCHIVED {fname}: {msg}")

    # Intentional negative calibration control: corrupt.edges
    graph_neg = parse_coloring(6, 6, 6, _read_witness_lines(repo_root, "corrupt.edges", bytes_cache))
    try:
        verify_src_graph(6, 6, 6, graph_neg)
    except ValueError as exc:
        require(
            str(exc) == "no rainbow geodesic 0->12 at distance 2",
            "corrupt.edges produced unexpected rejection message",
        )
        print(f"CALIBRATION NEGATIVE corrupt.edges: REJECTED as expected ({exc})\n")
    else:
        raise ValueError("corrupt.edges unexpectedly passed")


def expect_reject(fn, label):
    try:
        fn()
    except ValueError as exc:
        print(f"PASS {label}: rejected ({exc})")
        return
    raise ValueError(f"Hostile negative control did NOT reject: {label}")


def run_hostile_negative_controls(repo_root=ROOT, bytes_cache=None):
    print("=== 4. Hostile Negative Controls (10 Independent Controls) ===")
    sq5_lines = _read_witness_lines(repo_root, "square5.edges", bytes_cache)
    rect57_lines = _read_witness_lines(repo_root, "5x7_5_0_0.edges", bytes_cache)

    # NC1: Missing edge
    expect_reject(lambda: parse_coloring(5, 5, 4, sq5_lines[:-1]), "NC1 missing edge (49/50 on C_5 [] C_5)")

    # NC2: Duplicate edge
    expect_reject(lambda: parse_coloring(5, 5, 4, sq5_lines + [sq5_lines[0]]), "NC2 duplicate edge")

    # NC3: Non-edge substituted
    expect_reject(lambda: parse_coloring(5, 5, 4, ["0 2 0"] + sq5_lines[1:]), "NC3 non-edge (0, 2)")

    # NC4: Reversed endpoint order u > v
    u0, v0, c0 = sq5_lines[0].split(" ")
    expect_reject(lambda: parse_coloring(5, 5, 4, [f"{v0} {u0} {c0}"] + sq5_lines[1:]), "NC4 reversed endpoint order")

    # NC5: Extra color above D (c = k = 4 on 4-coloring)
    expect_reject(lambda: parse_coloring(5, 5, 4, [f"{u0} {v0} 4"] + sq5_lines[1:]), "NC5 out-of-palette color c=k")

    # NC6: Negative color c = -1
    expect_reject(lambda: parse_coloring(5, 5, 4, [f"{u0} {v0} -1"] + sq5_lines[1:]), "NC6 negative color c=-1")

    # NC7: Single-edge color corruption on C_5 [] C_5 breaks rainbow geodesic
    mut_c = (parse_strict_int(c0, "c0") + 1) % 4
    mut_sq5 = parse_coloring(5, 5, 4, [f"{u0} {v0} {mut_c}"] + sq5_lines[1:])
    expect_reject(lambda: verify_src_graph(5, 5, 4, mut_sq5), "NC7 1-edge color mutation on C_5 [] C_5")

    # NC8: Single-edge color corruption on C_5 [] C_7 breaks rainbow geodesic
    ru, rv, rc = rect57_lines[0].split(" ")
    mut_rect = parse_coloring(5, 7, 5, [f"{ru} {rv} {(parse_strict_int(rc, 'rc') + 1) % 5}"] + rect57_lines[1:])
    expect_reject(lambda: verify_src_graph(5, 7, 5, mut_rect), "NC8 1-edge color mutation on C_5 [] C_7")

    # NC9: Exact RC=PASS / SRC=FAIL separation control on C_5 [] C_5 (k = 6).
    sep_lines = []
    row0 = [0, 0, 1, 2, 5]
    row_other = [0, 1, 2, 0, 1]
    col_cols = [3, 4, 5, 3, 4]
    for x in range(5):
        for y in range(5):
            s = x * 5 + y
            hy = x * 5 + (y + 1) % 5
            hc = row0[y] if x == 0 else row_other[y]
            sep_lines.append(f"{min(s, hy)} {max(s, hy)} {hc}")
            vx = ((x + 1) % 5) * 5 + y
            vc = col_cols[x]
            sep_lines.append(f"{min(s, vx)} {max(s, vx)} {vc}")
    sep_graph = parse_coloring(5, 5, 6, sep_lines)
    rc_ok = verify_rc_graph(5, 5, 6, sep_graph)
    require(rc_ok.startswith("PASS_RC"), "NC9 RC check unexpectedly failed")
    expect_reject(
        lambda: verify_src_graph(5, 5, 6, sep_graph),
        "NC9 non-geodesic rainbow path rejected by src checker (RC=PASS, SRC=FAIL)",
    )

    # NC10: Sub-diameter palette k = 1 on C_3 [] C_3 (D = 2) rejected by both rc and src.
    sub_lines = []
    for x in range(3):
        for y in range(3):
            s = x * 3 + y
            hx = ((x + 1) % 3) * 3 + y
            vy = x * 3 + (y + 1) % 3
            sub_lines.append(f"{min(s, hx)} {max(s, hx)} 0")
            sub_lines.append(f"{min(s, vy)} {max(s, vy)} 0")
    sub_graph = parse_coloring(3, 3, 1, sub_lines)
    expect_reject(lambda: verify_rc_graph(3, 3, 1, sub_graph), "NC10a sub-diameter k=1 on C_3 [] C_3 (rc)")
    expect_reject(lambda: verify_src_graph(3, 3, 1, sub_graph), "NC10b sub-diameter k=1 on C_3 [] C_3 (src)")
    print("ALL 10 HOSTILE NEGATIVE CONTROLS PASSED\n")


def main(argv=None):
    args = sys.argv[1:] if argv is None else list(argv)
    if args:
        raise ValueError("Usage: python3 verification/verify_all.py")
    bytes_cache = {}
    verify_odd_squares(ROOT, bytes_cache)
    verify_c3_base_case()
    verify_archived_witnesses(ROOT, bytes_cache)
    run_hostile_negative_controls(ROOT, bytes_cache)
    print("=== 5. Post-Semantic Release Integrity ===")
    summary = verify_release_integrity(ROOT, bytes_cache=bytes_cache)
    print(
        f"PASS RELEASE INTEGRITY: files={summary['files_verified']} "
        f"immutable={summary['immutable_verified']} png_present={summary['png_present']}\n"
    )
    print("ALL VERIFICATION CHECKS PASSED 100%")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as exc:
        sys.exit(f"ERROR: {exc}")
