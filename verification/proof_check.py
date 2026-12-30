"""Finite stress tests for Lemma 1 and Lemma 2 in paper/PROOF.md (n = 5..25)."""
from pathlib import Path
from formula import diagonal_edges, diagonal_words

ROOT = Path(__file__).resolve().parent.parent


def audit_lemmas(a):
    n = 2 * a + 1
    h, v = diagonal_words(a)
    edges = {(u, w): c for u, w, c in diagonal_edges(a)}

    # Cross-check against archived witness file when present (n <= 21).
    archived = ROOT / "witnesses" / f"square{n}.edges"
    if archived.exists():
        disk_edges = {
            (u, w): c
            for u, w, c in (map(int, s.split()) for s in archived.read_text(encoding="ascii").splitlines())
        }
        assert disk_edges == edges, f"Formula mismatch against {archived.name}"

    def read(s, t):
        return edges[min(s, t), max(s, t)]

    h_read = [read(t * n, ((t + 1) % n) * n) for t in range(n)]
    v_read = [read(t * n, t * n + n - 1) for t in range(n)]
    assert h_read == h and v_read == v

    for (s, t), c in edges.items():
        x, y = divmod(s, n)
        u, w = divmod(t, n)
        if x == u:
            assert c == v[(x - (w if w - y == 1 else y)) % n]
        else:
            assert c == h[((x if u - x == 1 else u) - y) % n]

    for word in (h, v):
        assert all(len(set((word + word)[i:i + a])) == a for i in range(n))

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
            assert set(range(max(0, size - a), min(size, a) + 1)) <= counts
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
                    assert len(set(cols)) == length + s_cnt
                    split += 1
    print(f"PASS side={n} intervals={monotone} split_routes={split}")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled (do not pass -O)")
    for a_val in range(2, 13):
        audit_lemmas(a_val)
