"""64-Maze Blitz: exact shortest path for a batch of grid mazes.

Two exact BFS engines, chosen per maze:

* Bitset BFS (default): the grid is one big integer, one bit per cell,
  padded with a wall border. Expanding a frontier by one layer is a few
  C-level big-integer shifts/ORs/ANDs, so a layer costs the same however
  many cells it holds. This wins whenever the frontier is wide.
* Per-cell bidirectional BFS: for large, sparse, corridor-like mazes
  (serpentine / perfect mazes) the frontier stays a cell or two wide for
  thousands of layers, and visiting each open cell once in Python beats
  thousands of full-width big-integer layers. It also takes over mid-search
  if a bitset frontier is still tiny after 64 layers with most of the maze
  unvisited. Expanding the smaller side keeps it exact: the first time a
  newly reached cell is already visited from the other end, the two
  distances sum to the shortest path.

Parsing is one ``bytes.split()`` plus C-level ``bytes.translate`` /
``int(..., 2)`` to build each bitmask; no per-cell Python work on the
bitset path.
"""

import os
import sys

# '#' -> '0', everything else ('.', 'S', 'E') -> '1', for int(..., 2).
_TABLE = bytes(48 if i == 35 else 49 for i in range(256))
# '1' -> 1, everything else -> 0, to turn a visited mask into a bytearray.
_MARK = bytes(1 if i == 49 else 0 for i in range(256))


def _search_cells(grid, width, front_a, front_b, dist_a, dist_b, mark):
    """Bidirectional BFS over padded grid bytes.

    ``mark`` holds 1 for cells reached from S, 2 for cells reached from E;
    the two frontiers are the cells at exactly ``dist_a`` / ``dist_b``.
    The wall border (including the extra top/bottom rows the caller adds)
    means neighbour indices never wrap or leave the grid.
    """
    w = width
    g = grid
    while front_a and front_b:
        if len(front_a) <= len(front_b):
            dist_a += 1
            nxt = []
            append = nxt.append
            for i in front_a:
                for j in (i - 1, i + 1, i - w, i + w):
                    m = mark[j]
                    if m == 2:
                        return dist_a + dist_b
                    if m == 0 and g[j] != 35:  # not '#'
                        mark[j] = 1
                        append(j)
            front_a = nxt
        else:
            dist_b += 1
            nxt = []
            append = nxt.append
            for i in front_b:
                for j in (i - 1, i + 1, i - w, i + w):
                    m = mark[j]
                    if m == 1:
                        return dist_a + dist_b
                    if m == 0 and g[j] != 35:
                        mark[j] = 2
                        append(j)
            front_b = nxt
    return -1


def solve(data):
    tok = data.split()
    if not tok:
        return b""
    t = int(tok[0])
    pos = 1
    out = []
    append = out.append
    table = _TABLE
    for _ in range(t):
        r = int(tok[pos])
        c = int(tok[pos + 1])
        rows = tok[pos + 2:pos + 2 + r]
        pos += 2 + r
        # Pad with a wall border so left/right shifts land on walls
        # instead of wrapping into the neighbouring row.
        grid = b"#" + b"##".join(rows) + b"#"
        n = len(grid)
        width = c + 2
        s_i = grid.find(83)  # 'S'
        e_i = grid.find(69)  # 'E'
        if r * c >= 3600 and grid.count(46) + 2 < 0.55 * r * c:
            # Large and sparse: corridor-like, per-cell search wins.
            wall = b"#" * width
            mark = bytearray(n + 2 * width)
            mark[s_i + width] = 1
            mark[e_i + width] = 2
            append(str(_search_cells(wall + grid + wall, width,
                                     [s_i + width], [e_i + width], 0, 0, mark)))
            continue
        open_cells = int(grid.translate(table), 2)
        start = 1 << (n - 1 - s_i)
        goal = 1 << (n - 1 - e_i)
        remaining = open_cells ^ start
        frontier = start
        dist = 0
        ans = -1
        while frontier:
            dist += 1
            frontier = ((frontier << 1) | (frontier >> 1)
                        | (frontier << width) | (frontier >> width)) & remaining
            if frontier & goal:
                ans = dist
                break
            remaining ^= frontier
            if (dist == 64 and frontier.bit_count() <= 4
                    and remaining.bit_count() >= 6000):
                # Still a thread after 64 layers with most cells ahead:
                # hand the exact state to the per-cell search.
                wall = b"#" * width
                visited = open_cells ^ remaining
                mark = bytearray(width)
                mark += format(visited, "b").zfill(n).encode().translate(_MARK)
                mark += bytearray(width)
                front_a = []
                f = frontier
                while f:
                    lsb = f & -f
                    front_a.append(n - lsb.bit_length() + width)
                    f ^= lsb
                mark[e_i + width] = 2
                ans = _search_cells(wall + grid + wall, width,
                                    front_a, [e_i + width], dist, 0, mark)
                break
        append(str(ans))
    return ("\n".join(out) + "\n").encode()


def main():
    try:
        names = [name for name in os.listdir("/input") if name.endswith(".in")]
    except OSError:
        names = []
    if names:
        name = names[0]
        with open("/input/" + name, "rb") as fh:
            data = fh.read()
        result = solve(data)
        os.makedirs("/output", exist_ok=True)
        out_path = "/output/" + name[:-3] + ".out"
        with open(out_path, "wb") as fh:
            fh.write(result)
        os.chmod(out_path, 0o644)
    else:
        # Public-sample fallback: no /input file, use stdin/stdout.
        sys.stdout.buffer.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
