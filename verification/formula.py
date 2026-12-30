"""Construct the diagonal edge-coloring of C_n [] C_n for odd n = 2a + 1 >= 5."""
from pathlib import Path


def diagonal_words(a):
    """Return the length-(2a+1) words (H, V) from paper/PROOF.md."""
    if a < 2:
        raise ValueError("Diagonal word construction requires a >= 2 (odd n >= 5)")
    a_list = list(range(a - 1))          # A_0 .. A_{a-2}
    z_col = a - 1                        # Z
    b_list = list(range(a, 2 * a - 1))   # B_0 .. B_{a-2}
    x_col = 2 * a - 1                    # X

    a_prime = a_list[:-1]
    a_star = a_list[-1]
    b_prime = b_list[:-1]
    b_star = b_list[-1]

    h_word = a_list + [z_col] + a_prime + [x_col, a_star, z_col]
    v_word = b_prime + [x_col, z_col, b_star] + b_prime + [z_col, b_star]
    assert len(h_word) == 2 * a + 1 and len(v_word) == 2 * a + 1
    return h_word, v_word


def diagonal_edges(a):
    """Return sorted list of (u, v, color) edge triples for C_{2a+1} [] C_{2a+1}."""
    n = 2 * a + 1
    h_word, v_word = diagonal_words(a)
    lines = []
    for x in range(n):
        for y in range(n):
            s = x * n + y
            t = (x - y) % n
            for r, c in [(((x + 1) % n) * n + y, h_word[t]), (x * n + (y - 1) % n, v_word[t])]:
                lines.append((min(s, r), max(s, r), c))
    lines.sort()
    return lines


def write_witness(a, out_dir=None):
    n = 2 * a + 1
    target_dir = Path(out_dir) if out_dir is not None else Path(__file__).resolve().parent.parent / "witnesses"
    path = target_dir / f"square{n}.edges"
    path.write_text("".join(f"{u} {v} {c}\n" for u, v, c in diagonal_edges(a)), encoding="ascii")
    return path


if __name__ == "__main__":
    for a_val in range(2, 11):
        p = write_witness(a_val)
        print(f"Wrote {p}")
