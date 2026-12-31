"""Standalone exact strong rainbow connection verifier.

Usage: python3 verification/verify.py M N K edge_file
The graph is C_M [] C_N with vertex label x*N + y for (x, y) in Z_M x Z_N.
No solver or saved paths are needed.
"""
import sys

sys.dont_write_bytecode = True

from collections import Counter, deque
import os

_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if _SCRIPT_DIR not in sys.path:
    sys.path.insert(0, _SCRIPT_DIR)

from integrity import (
    decode_strict_utf8_lf,
    parse_strict_int,
    read_regular_file_bytes,
    require,
    require_int,
    split_lf_lines,
)

_FORBIDDEN_LINE_CHARS = frozenset(
    ("\x00", "\r", "\x0b", "\x0c", "\x1c", "\x1d", "\x1e", "\x85", "\u2028", "\u2029", "\t")
)


def parse_coloring(m, n, k, lines):
    """Parse and strictly validate an edge-coloring of C_m [] C_n."""
    require_int(m, "m", min_val=3)
    require_int(n, "n", min_val=3)
    require_int(k, "k", min_val=1)
    size = m * n
    graph = [{} for _ in range(size)]
    for raw in lines:
        require(type(raw) is str, "invalid line type")
        line = raw[:-1] if raw.endswith("\n") else raw
        if "\n" in line:
            raise ValueError("invalid line format")
        for ch in _FORBIDDEN_LINE_CHARS:
            if ch in line:
                raise ValueError("invalid line format")
        if not line or line != line.strip(" "):
            raise ValueError("invalid line format")
        parts = line.split(" ")
        if len(parts) != 3:
            raise ValueError("invalid line format")
        x = parse_strict_int(parts[0], "u")
        y = parse_strict_int(parts[1], "v")
        c = parse_strict_int(parts[2], "color")
        if not (0 <= x < y < size and 0 <= c < k):
            raise ValueError("invalid edge, order or color")
        i, j = divmod(x, n)
        u, v = divmod(y, n)
        if not (
            (i == u and (v - j) % n in (1, n - 1))
            or (j == v and (u - i) % m in (1, m - 1))
        ):
            raise ValueError("nonedge")
        if y in graph[x]:
            raise ValueError("duplicate")
        graph[x][y] = graph[y][x] = 1 << c
    if any(len(adj) != 4 for adj in graph):
        raise ValueError("missing edge")
    return graph


def _validate_graph_arg(m, n, k, graph):
    require_int(m, "m", min_val=3)
    require_int(n, "n", min_val=3)
    require_int(k, "k", min_val=1)
    size = m * n
    require(type(graph) is list and len(graph) == size, "invalid graph container")
    for adj in graph:
        require(type(adj) is dict, "invalid adjacency map")


def verify_src_graph(m, n, k, graph):
    """Verify strong rainbow connectivity (src <= k) on all ordered pairs."""
    _validate_graph_arg(m, n, k, graph)
    size = m * n
    hist = Counter()
    for s in range(size):
        d = [-1] * size
        d[s] = 0
        todo = deque([s])
        while todo:
            x = todo.popleft()
            for y in graph[x]:
                if d[y] == -1:
                    d[y] = d[x] + 1
                    todo.append(y)
        states = [set() for _ in range(size)]
        states[s].add(0)
        todo = deque([(s, 0)])
        while todo:
            x, used = todo.popleft()
            dx = d[x]
            for y, bit in graph[x].items():
                if d[y] != dx + 1 or (used & bit):
                    continue
                nxt = used | bit
                if nxt not in states[y]:
                    states[y].add(nxt)
                    todo.append((y, nxt))
        for t in range(size):
            a = abs(s // n - t // n)
            b = abs(s % n - t % n)
            if d[t] != min(a, m - a) + min(b, n - b):
                raise ValueError("distance mismatch")
            if not states[t]:
                raise ValueError(f"no rainbow geodesic {s}->{t} at distance {d[t]}")
            if s < t:
                hist[d[t]] += 1
    palette = len({b for adj in graph for b in adj.values()})
    diam = max(hist)
    layers = ",".join(str(hist[i]) for i in range(1, diam + 1))
    return (
        f"PASS {m}x{n} V={size} E={2 * size} colors={palette}/{k} D={diam} "
        f"ordered={size * (size - 1)} pairs={sum(hist.values())} layers={layers}"
    )


def verify_rc_graph(m, n, k, graph):
    """Verify ordinary (not necessarily geodesic) rainbow connectivity (rc <= k)."""
    _validate_graph_arg(m, n, k, graph)
    size = m * n
    for s in range(size):
        visited = [set() for _ in range(size)]
        reached = [False] * size
        visited[s].add(0)
        reached[s] = True
        reached_count = 1
        todo = deque([(s, 0)])
        while todo and reached_count < size:
            x, used = todo.popleft()
            for y, bit in graph[x].items():
                if used & bit:
                    continue
                nxt = used | bit
                if nxt not in visited[y]:
                    visited[y].add(nxt)
                    if not reached[y]:
                        reached[y] = True
                        reached_count += 1
                    todo.append((y, nxt))
        for t in range(size):
            if not reached[t]:
                raise ValueError(f"no rainbow path {s}->{t}")
    return f"PASS_RC {m}x{n} V={size} colors_bound={k}"


def check(m, n, k, path):
    """Strictly read and verify an edge-coloring file without following symlinks or blocking."""
    require_int(m, "m", min_val=3)
    require_int(n, "n", min_val=3)
    require_int(k, "k", min_val=1)
    raw_path = os.fspath(path) if isinstance(path, os.PathLike) else path
    raw_bytes = read_regular_file_bytes(raw_path)
    text = decode_strict_utf8_lf(raw_bytes, require_trailing_lf=True, ascii_only=True, label="edge_file")
    lines = split_lf_lines(text, label="edge_file")
    graph = parse_coloring(m, n, k, lines)
    msg = verify_src_graph(m, n, k, graph)
    print(msg)
    return msg


if __name__ == "__main__":
    try:
        if len(sys.argv) != 5:
            raise ValueError("usage: verify.py M N K edge_file")
        _, m_arg, n_arg, k_arg, path_arg = sys.argv
        check(
            parse_strict_int(m_arg, "M", min_val=3),
            parse_strict_int(n_arg, "N", min_val=3),
            parse_strict_int(k_arg, "K", min_val=1),
            path_arg,
        )
    except (ValueError, OSError) as exc:
        sys.exit(f"REJECT {exc}")
