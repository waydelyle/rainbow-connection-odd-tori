"""Standalone exact strong rainbow connection verifier.

Usage: python3 verification/verify.py M N K edge_file
The graph is C_M [] C_N with vertex label x*N + y for (x, y) in Z_M x Z_N.
No solver or saved paths are needed.
"""
from collections import Counter, deque
import sys


def parse_coloring(m, n, k, lines):
    """Parse and strictly validate an edge-coloring of C_m [] C_n."""
    if min(m, n) < 3 or k < 1:
        raise ValueError("invalid parameters")
    size = m * n
    graph = [{} for _ in range(size)]
    for raw in lines:
        parts = raw.split()
        if len(parts) != 3:
            raise ValueError("invalid line format")
        x, y, c = map(int, parts)
        if not (0 <= x < y < size and 0 <= c < k):
            raise ValueError("invalid edge, order or color")
        i, j = divmod(x, n)
        u, v = divmod(y, n)
        if not ((i == u and (v - j) % n in (1, n - 1)) or
                (j == v and (u - i) % m in (1, m - 1))):
            raise ValueError("nonedge")
        if y in graph[x]:
            raise ValueError("duplicate")
        graph[x][y] = graph[y][x] = 1 << c
    if any(len(adj) != 4 for adj in graph):
        raise ValueError("missing edge")
    return graph


def verify_src_graph(m, n, k, graph):
    """Verify strong rainbow connectivity (src <= k) on all ordered pairs."""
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
    with open(path, encoding="ascii") as data:
        graph = parse_coloring(m, n, k, data)
    msg = verify_src_graph(m, n, k, graph)
    print(msg)
    return msg


if __name__ == "__main__":
    try:
        _, m_arg, n_arg, k_arg, path_arg = sys.argv
        check(int(m_arg), int(n_arg), int(k_arg), path_arg)
    except (ValueError, OSError) as exc:
        sys.exit(f"REJECT {exc}")
