# Maze Shortest-Path Solver: Fastest Python 3.13 Entry

[![make.fun · u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447) [![rank](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/Mulyana01/maze-shortest-path-entry/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447) [![reward](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/Mulyana01/maze-shortest-path-entry/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)

Fastest-Python entry for the make.fun bounty
[Fastest Python 3.13 Maze Shortest-Path Solver](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447):
given a file of grid mazes (`#` wall, `.` open, one `S`, one `E`,
mazes separated by an empty line), print the length of the shortest
4-directional S->E path per maze, or -1 when there is none.

`main.py` (Python 3.13, standard library only) reads the mazes from
the single file in `/input/<id>.in` and writes the answers to
`/output/<id>.out` (`MAKEFUN_INPUT_DIR` / `MAKEFUN_OUTPUT_DIR`
override those directories), falling back to stdin/stdout when no
input file is present.

## How it works

Two engines, chosen per maze from a sampled wall density, the maze
shape and the Manhattan distance, with constants calibrated by
benchmarking both engines on generated mazes (perfect, looped,
serpentine, random walls, lattice, open):

- **Bit-parallel BFS** for open, lattice and lightly walled grids.
  The whole maze becomes one big int, one bit per cell, with each
  row's newline turning into a padding zero bit so shifts by 1 and
  by the row stride move the frontier without wrapping around the
  edges. Frontiers grow from both ends (three S levels per E level,
  so a shut-in E still ends the search quickly). A discovery-rate
  check abandons this engine for the cell engine if the frontier
  turns out to be crawling through corridors, where bit-parallel
  cost grows with path length times grid size.
- **Cell bidirectional BFS** for perfect/looped mazes, serpentines
  and dense walls. A flat list grid (0 open, 1 wall, 2/3 visited
  from each side; the newline column and padded top/bottom rows are
  walls, so the inner loop needs no bounds checks), always
  expanding the smaller frontier one level at a time.

Both engines share the meeting rule: expanding one full level at a
time, the first level whose new cells touch the other side's
current frontier closes a shortest path. Small mazes go straight to
the cell engine, a wall-free maze is answered by its Manhattan
distance, and adjacent S/E answer 1 immediately.
