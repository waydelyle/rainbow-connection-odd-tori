"""Construct the diagonal edge-coloring of C_n [] C_n for odd n = 2a + 1 >= 5."""
import sys

sys.dont_write_bytecode = True

import os

_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if _SCRIPT_DIR not in sys.path:
    sys.path.insert(0, _SCRIPT_DIR)

from integrity import (
    atomic_write_in_dir_fd,
    get_repo_root,
    read_repo_file_bytes,
    require,
    require_int,
    resolve_safe_path,
    verify_release_integrity,
)


def diagonal_words(a):
    """Return the length-(2a+1) words (H, V) from paper/PROOF.md."""
    require_int(a, "a", min_val=2)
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
    require(len(h_word) == 2 * a + 1 and len(v_word) == 2 * a + 1, "Diagonal word length mismatch")
    return h_word, v_word


def diagonal_edges(a):
    """Return sorted list of (u, v, color) edge triples for C_{2a+1} [] C_{2a+1}."""
    require_int(a, "a", min_val=2)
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


def format_witness_bytes(a):
    """Render diagonal witness lines as strict ASCII LF-terminated bytes."""
    require_int(a, "a", min_val=2)
    text = "".join(f"{u} {v} {c}\n" for u, v, c in diagonal_edges(a))
    return text.encode("ascii")


def write_witness(a, out_dir=None):
    """Atomically write square{2a+1}.edges into out_dir (or witnesses/) via dir_fd."""
    require_int(a, "a", min_val=2)
    n = 2 * a + 1
    if out_dir is None:
        raw_dir = f"{get_repo_root(__file__)}/witnesses"
    else:
        raw_dir = os.fspath(out_dir) if isinstance(out_dir, os.PathLike) else out_dir
    safe_dir = resolve_safe_path(raw_dir, must_exist=True, expect_dir=True)
    filename = f"square{n}.edges"
    payload = format_witness_bytes(a)

    dir_flags = os.O_RDONLY | getattr(os, "O_DIRECTORY", 0) | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_CLOEXEC", 0)
    dir_fd = os.open(safe_dir, dir_flags)
    try:
        atomic_write_in_dir_fd(dir_fd, filename, payload)
    finally:
        os.close(dir_fd)
    return f"{safe_dir}/{filename}"


def main(argv=None):
    args = sys.argv[1:] if argv is None else list(argv)
    if args not in ([], ["--check"]):
        raise ValueError("Usage: python3 verification/formula.py [--check]")
    check_only = args == ["--check"]
    root = get_repo_root(__file__)
    bytes_cache = {}

    for a_val in range(2, 11):
        n = 2 * a_val + 1
        rel = f"witnesses/square{n}.edges"
        expected = format_witness_bytes(a_val)
        if check_only:
            actual = read_repo_file_bytes(root, rel, bytes_cache=bytes_cache)
            require(actual == expected, f"Archived witness mismatch: {rel}")
            print(f"CHECK OK {rel}")
        else:
            path = write_witness(a_val, out_dir=f"{root}/witnesses")
            bytes_cache[rel] = expected
            print(f"Wrote {path}")

    summary = verify_release_integrity(root, bytes_cache=bytes_cache)
    print(f"RELEASE INTEGRITY OK: {summary['files_verified']} files verified")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as exc:
        sys.exit(f"ERROR: {exc}")
