"""64-Maze Blitz: exact shortest path for a batch of grid mazes.

Each maze becomes one big integer, one bit per cell, padded with a wall
border. Expanding a BFS frontier by one layer is then a few C-level
big-integer shifts/ORs/ANDs instead of a Python loop over cells.
"""

import os
import sys

# '#' -> '0', everything else ('.', 'S', 'E') -> '1', for int(..., 2).
_TABLE = bytes(48 if i == 35 else 49 for i in range(256))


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
        open_cells = int(grid.translate(table), 2)
        start = 1 << (n - 1 - grid.find(83))   # 'S'
        goal = 1 << (n - 1 - grid.find(69))    # 'E'
        remaining = open_cells ^ start
        frontier = start
        dist = 0
        while frontier:
            dist += 1
            frontier = ((frontier << 1) | (frontier >> 1)
                        | (frontier << width) | (frontier >> width)) & remaining
            if frontier & goal:
                break
            remaining ^= frontier
        else:
            dist = -1
        append(str(dist))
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
        sys.stdout.buffer.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
