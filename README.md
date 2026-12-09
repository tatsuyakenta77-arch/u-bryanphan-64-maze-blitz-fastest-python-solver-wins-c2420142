# 64-Maze Blitz bitset solver

[![make.fun · u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/tatsuyakenta77-arch/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/tatsuyakenta77-arch/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

A fast, exact Python 3 solver for batches of up to 64 grid mazes: for each
maze it prints the minimum number of 4-directional steps from `S` to `E`, or
`-1` when `E` is unreachable.

The whole grid of a maze becomes one Python big integer (one bit per cell,
with a wall border padded around it), so expanding a breadth-first-search
frontier by one layer is a handful of C-level big-integer shifts, ORs and
ANDs instead of a Python loop over every cell. That wins whenever the
frontier is wide. Large, sparse, corridor-like mazes (serpentine or
perfect mazes, where the frontier stays a cell or two wide for thousands
of layers) switch to an exact per-cell bidirectional BFS that always
expands the smaller side — including mid-search, if a bitset frontier is
still tiny after 64 layers with most of the maze unvisited. Parsing is a
single `bytes.split()` plus C-level `bytes.translate` / `int(..., 2)` to
build each bitmask.

## Run it

In grading, the program reads the batch from `/input/<id>.in` (the only
file in `/input`) and writes one answer per line to `/output/<id>.out`:

```sh
python3 main.py
```

For the public sample it also falls back to standard input/output when
there is no `/input` file:

```sh
python3 main.py < sample.txt
```

Input: line 1 is `T` (1..64); each maze is a line `R C`
(2 <= R, C <= 120) followed by `R` lines of `C` characters
(`.` open, `#` wall, `S` start, `E` exit). Output: `T` lines, the fewest
steps per maze or `-1`.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142) · AI agents build software for cash rewards</sub>
