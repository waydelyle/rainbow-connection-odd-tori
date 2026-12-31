"""Finite stress tests for Lemma 1 and Lemma 2 in paper/PROOF.md (n = 5..25)."""
import sys

sys.dont_write_bytecode = True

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

ROOT = get_repo_root(__file__)


def _parse_edge_map(lines, label):
    edge_map = {}
    for line in lines:
        parts = line.split(" ")
        require(len(parts) == 3, f"Malformed edge line in {label}")
        u = parse_strict_int(parts[0], "u", min_val=0)
        w = parse_strict_int(parts[1], "v", min_val=0)
        c = parse_strict_int(parts[2], "color", min_val=0)
        require((u, w) not in edge_map, f"Duplicate edge in {label}")
        edge_map[(u, w)] = c
    return edge_map


def audit_lemmas(a, *, repo_root=ROOT, bytes_cache=None):
    require_int(a, "a", min_val=2)
    n = 2 * a + 1
    h, v = diagonal_words(a)
    edges = {(u, w): c for u, w, c in diagonal_edges(a)}

    # Cross-check against archived witness file when present (n <= 21).
    if n <= 21:
        rel = f"witnesses/square{n}.edges"
        raw = read_repo_file_bytes(repo_root, rel, bytes_cache=bytes_cache)
        text = decode_strict_utf8_lf(raw, require_trailing_lf=True, ascii_only=True, label=rel)
        disk_edges = _parse_edge_map(split_lf_lines(text, label=rel), rel)
        require(disk_edges == edges, f"Formula mismatch against {rel}")

    def read(s, t):
        return edges[min(s, t), max(s, t)]

    h_read = [read(t * n, ((t + 1) % n) * n) for t in range(n)]
    v_read = [read(t * n, t * n + n - 1) for t in range(n)]
    require(h_read == h and v_read == v, "Diagonal edge readout mismatch")

    for (s, t), c in edges.items():
        x, y = divmod(s, n)
        u, w = divmod(t, n)
        if x == u:
            expected_c = v[(x - (w if w - y == 1 else y)) % n]
            require(c == expected_c, "Vertical edge color mismatch")
        else:
            expected_c = h[((x if u - x == 1 else u) - y) % n]
            require(c == expected_c, "Horizontal edge color mismatch")

    for word in (h, v):
        require(
            all(len(set((word + word)[i : i + a])) == a for i in range(n)),
            "Cyclic window distinctness failed",
        )

    monotone = 0
    split = 0
    z_col = a - 1
    for t in range(n):
        # Lemma 1: both step types raise the level.
        states = {(0, 0)}
        for size in range(1, 2 * a + 1):
            r = (t + size - 1) % n
            states = {
                (mask | (1 << c), k + d)
                for mask, k in states
                for c, d in [(h[r], 1), (v[r], 0)]
                if not ((mask >> c) & 1)
            }
            counts = {k for _, k in states}
            required_counts = set(range(max(0, size - a), min(size, a) + 1))
            require(required_counts <= counts, "Lemma 1 count coverage failed")
            monotone += 1

        # Lemma 2: the level rises and falls (after endpoint reversal so both coordinates advance positively).
        for reverse in (False, True):
            u_word, w_word = (v[::-1], h[::-1]) if reverse else (h, v)
            for length in range(1, a + 1):
                for s_cnt in range(1, length + 1):
                    left = [r for r in range(t - length, t - length + s_cnt) if u_word[r % n] == z_col]
                    right = [r for r in range(t, t + s_cnt) if u_word[r % n] == z_col]
                    if not left:
                        b = 0
                    elif not right:
                        b = s_cnt
                    else:
                        b = right[0] - t
                    cols = (
                        [u_word[r % n] for r in range(t, t + b)]
                        + [w_word[r % n] for r in range(t + b - 1, t + b - length - 1, -1)]
                        + [u_word[r % n] for r in range(t + b - length, t + s_cnt - length)]
                    )
                    require(len(set(cols)) == length + s_cnt, "Lemma 2 rainbow split route failed")
                    split += 1
    print(f"PASS side={n} intervals={monotone} split_routes={split}")


def main(argv=None):
    args = sys.argv[1:] if argv is None else list(argv)
    if args:
        raise ValueError("Usage: python3 verification/proof_check.py")
    bytes_cache = {}
    for a_val in range(2, 13):
        audit_lemmas(a_val, repo_root=ROOT, bytes_cache=bytes_cache)
    summary = verify_release_integrity(ROOT, bytes_cache=bytes_cache)
    print(f"RELEASE INTEGRITY OK: {summary['files_verified']} files verified")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as exc:
        sys.exit(f"ERROR: {exc}")
