"""Maze shortest-path solver: hybrid bit-parallel / bidirectional BFS.

Reads a file holding several grid mazes ('#' wall, '.' open, one 'S',
one 'E', mazes separated by one empty line) from the single file in
MAKEFUN_INPUT_DIR (default /input) and writes one answer per maze --
the length of the shortest 4-directional S->E path, or -1 -- to the
matching file in MAKEFUN_OUTPUT_DIR (default /output).  With no input
file present it falls back to stdin/stdout.

Two engines, chosen per maze from a sampled wall density, the maze
shape and the Manhattan distance (constants calibrated by benchmark):

* Bit-parallel BFS: the whole maze is one big int (one bit per cell,
  the newline of each row becoming a padding zero bit, so shifts by
  1 and by the row stride move the frontier without wrapping).
  Frontiers grow from both S and E (three S levels per E level, so a
  shut-in E still kills the search quickly).  Cost is roughly
  distance x cells in C-speed word operations, which wins on open,
  lattice and lightly walled grids.  A discovery-rate check every
  128 levels abandons it for the cell engine if the frontier turns
  out to be crawling through corridors, where its cost would grow
  with the path length instead.
* Cell bidirectional BFS over a flat list grid (0 open, 1 wall,
  2/3 visited from each side), always expanding the smaller
  frontier a level at a time.  Wins on perfect/looped mazes,
  serpentines and dense walls, where frontiers stay small.

Meeting rule for both engines: expanding one full level at a time,
the first level whose new cells touch the other side's current
frontier closes a shortest path of da + db + 1 moves (any cell of
the other side reached at that moment is necessarily in its current
frontier, and any shorter path would already have met).
"""
import os
import sys

# '#' and '\n' -> wall/padding, '.' 'S' 'E' -> open.
TAB_CELL = bytes.maketrans(b"#.\nSE", b"\x01\x00\x01\x00\x00")
TAB_BIT = bytes.maketrans(b"#.\nSE", b"01011")


def cell_bidir(block, stride, s_pos, e_pos):
    """Bidirectional BFS on a flat list grid; the newline column and
    the padded top/bottom rows are walls, so no bounds checks."""
    g = list(bytearray(b"\x01" * stride + block.translate(TAB_CELL)
                       + b"\x01" * stride))
    s = s_pos + stride
    e = e_pos + stride
    g[s] = 2
    g[e] = 3
    fa = [s]
    fb = [e]
    da = db = 0
    while fa and fb:
        if len(fa) <= len(fb):
            nf = []
            app = nf.append
            da += 1
            for p in fa:
                n = p - 1
                v = g[n]
                if not v:
                    g[n] = 2
                    app(n)
                elif v == 3:
                    return da + db
                n = p + 1
                v = g[n]
                if not v:
                    g[n] = 2
                    app(n)
                elif v == 3:
                    return da + db
                n = p - stride
                v = g[n]
                if not v:
                    g[n] = 2
                    app(n)
                elif v == 3:
                    return da + db
                n = p + stride
                v = g[n]
                if not v:
                    g[n] = 2
                    app(n)
                elif v == 3:
                    return da + db
            fa = nf
        else:
            nf = []
            app = nf.append
            db += 1
            for p in fb:
                n = p - 1
                v = g[n]
                if not v:
                    g[n] = 3
                    app(n)
                elif v == 2:
                    return da + db
                n = p + 1
                v = g[n]
                if not v:
                    g[n] = 3
                    app(n)
                elif v == 2:
                    return da + db
                n = p - stride
                v = g[n]
                if not v:
                    g[n] = 3
                    app(n)
                elif v == 2:
                    return da + db
                n = p + stride
                v = g[n]
                if not v:
                    g[n] = 3
                    app(n)
                elif v == 2:
                    return da + db
            fb = nf
    return -1


def bit_bidir(block, stride, s_pos, e_pos, cells):
    """Bit-parallel bidirectional BFS (3 S levels per E level).
    Returns the answer, or None if the discovery rate collapses and
    the caller should restart with the cell engine."""
    length = len(block)
    openm = int(block.translate(TAB_BIT), 2)
    sb = 1 << (length - 1 - s_pos)
    eb = 1 << (length - 1 - e_pos)
    fa = sb
    fb = eb
    ua = openm ^ sb  # open cells not yet reached from S
    ub = openm ^ eb  # open cells not yet reached from E
    da = db = 0
    cycles = 0
    prev_ua = openm.bit_count() - 1
    prev_steps = 0
    rate_floor = cells / 4000.0
    while fa and fb:
        da += 1
        fa = ((fa << 1) | (fa >> 1) | (fa << stride) | (fa >> stride)) & ua
        if fa & fb:
            return da + db
        ua ^= fa
        if not fa:
            break
        da += 1
        fa = ((fa << 1) | (fa >> 1) | (fa << stride) | (fa >> stride)) & ua
        if fa & fb:
            return da + db
        ua ^= fa
        if not fa:
            break
        da += 1
        fa = ((fa << 1) | (fa >> 1) | (fa << stride) | (fa >> stride)) & ua
        if fa & fb:
            return da + db
        ua ^= fa
        if not fa:
            break
        db += 1
        fb = ((fb << 1) | (fb >> 1) | (fb << stride) | (fb >> stride)) & ub
        if fb & fa:
            return da + db
        ub ^= fb
        cycles += 1
        if cycles == 32 or (cycles > 32 and cycles % 64 == 0):
            # Discovery rate over the last stretch (S side only,
            # scaled up for the E levels).  Corridor crawling shows
            # up as a rate far below what the cell engine achieves.
            steps = da + db
            ua_count = ua.bit_count()
            rate = (prev_ua - ua_count) * 1.33 / (steps - prev_steps)
            # The first check uses a lower floor: a frontier growing
            # out of a corner is still small at 128 levels even on
            # grids where bit-parallel wins easily.
            floor = rate_floor / 3.0 if cycles == 32 else rate_floor
            if rate < floor:
                return None
            prev_ua = ua_count
            prev_steps = steps
    return -1


def solve_block(block):
    w = block.find(b"\n")
    if w < 0:
        w = len(block)
    stride = w + 1
    s_pos = block.find(b"S")
    e_pos = block.find(b"E")
    sr, sc = divmod(s_pos, stride)
    er, ec = divmod(e_pos, stride)
    manh = abs(sr - er) + abs(sc - ec)
    if manh == 1:
        return 1
    rows = (len(block) + 1) // stride
    cells = rows * w
    if cells < 256:
        return cell_bidir(block, stride, s_pos, e_pos)
    if b"#" not in block:
        return manh
    # Wall density from three chunks spread over the maze.
    length = len(block)
    chunk = 1024
    if length <= chunk * 3:
        sample = block
        walls = sample.count(b"#")
        sample_len = len(sample)
    else:
        third = length // 3
        walls = (block[:chunk].count(b"#")
                 + block[third:third + chunk].count(b"#")
                 + block[2 * third:2 * third + chunk].count(b"#"))
        sample_len = chunk * 3
    wall_frac = walls / sample_len * stride / w  # undo newline dilution
    if wall_frac > 0.47:
        return cell_bidir(block, stride, s_pos, e_pos)
    # Predicted costs (ns, benchmark-calibrated): bit-parallel pays
    # per level over the whole grid, the cell engine pays per cell
    # visited.  Dense walls stretch the true distance past Manhattan
    # and shrink the region the cell engine has to visit.
    dense = wall_frac - 0.25
    if dense < 0.0:
        dense = 0.0
    bit_pred = (manh * (1.0 + dense * 4.0) * cells
                * (0.10 + stride * 0.000045))
    cell_pred = cells * (1.0 - wall_frac) * 300.0 * (1.0 - dense * 1.5)
    if bit_pred > cell_pred:
        return cell_bidir(block, stride, s_pos, e_pos)
    ans = bit_bidir(block, stride, s_pos, e_pos, cells)
    if ans is None:
        return cell_bidir(block, stride, s_pos, e_pos)
    return ans


def run(data):
    if b"\r" in data:
        data = data.replace(b"\r\n", b"\n").replace(b"\r", b"\n")
    out = []
    for block in data.split(b"\n\n"):
        block = block.strip(b"\n")
        if block:
            out.append(str(solve_block(block)))
    if not out:
        return ""
    return "\n".join(out) + "\n"


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = None
    try:
        for entry in sorted(os.listdir(in_dir)):
            if entry.endswith(".in"):
                name = entry
                break
    except OSError:
        name = None
    if name is None:
        sys.stdout.write(run(sys.stdin.buffer.read()))
        return
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = fh.read()
    result = run(data)
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as fh:
        fh.write(result)


if __name__ == "__main__":
    main()
