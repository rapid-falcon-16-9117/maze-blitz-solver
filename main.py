"""Fast exact shortest-path solver for batches of grid mazes.

Reads a batch from /input/<id>.in (one file in /input) and writes one
answer per maze to /output/<id>.out. Falls back to stdin/stdout when
there is no /input directory (the public sample check).

Method: bidirectional breadth-first search over a flat grid padded with
a one-cell wall border, so neighbour lookups never need bounds checks.
Each side expands one whole layer at a time, always expanding the
smaller frontier first. The first layer in which the frontiers meet
yields the shortest path: every candidate found in that layer is the
length of a real S-E path, and the shortest path's node at that layer's
distance from S is already visited from E, so the layer minimum is the
true shortest distance.
"""

import os
import sys

WALL = 35  # ord('#')
# bytearray translate table: walls -> 4, everything else -> 0 (open).
_SEEN_TABLE = bytes(4 if i == WALL else 0 for i in range(256))


def expand(seen, width, front, dist_a, dist_b, mine, theirs):
    """Expand one BFS layer of side A; return (next_frontier, best_meet).

    seen is a shared bytearray: 0 = unvisited open cell, 1 = visited
    from S, 2 = visited from E, 3 = visited from both, 4 = wall. One
    bytearray lookup per neighbour replaces the wall-byte plus two
    distance-list lookups of the plain version. best_meet is the
    smallest dist_a + dist_b found where a generated cell was already
    visited from side B, or 0 when the frontiers did not meet.
    """
    nxt = []
    append = nxt.append
    best = 0
    for u in front:
        du = dist_a[u] + 1
        v = u - width
        s = seen[v]
        if s == 0:
            dist_a[v] = du
            seen[v] = mine
            append(v)
        elif s == theirs:
            c = du + dist_b[v]
            if not best or c < best:
                best = c
            dist_a[v] = du
            seen[v] = 3
            append(v)
        v = u - 1
        s = seen[v]
        if s == 0:
            dist_a[v] = du
            seen[v] = mine
            append(v)
        elif s == theirs:
            c = du + dist_b[v]
            if not best or c < best:
                best = c
            dist_a[v] = du
            seen[v] = 3
            append(v)
        v = u + 1
        s = seen[v]
        if s == 0:
            dist_a[v] = du
            seen[v] = mine
            append(v)
        elif s == theirs:
            c = du + dist_b[v]
            if not best or c < best:
                best = c
            dist_a[v] = du
            seen[v] = 3
            append(v)
        v = u + width
        s = seen[v]
        if s == 0:
            dist_a[v] = du
            seen[v] = mine
            append(v)
        elif s == theirs:
            c = du + dist_b[v]
            if not best or c < best:
                best = c
            dist_a[v] = du
            seen[v] = 3
            append(v)
    return nxt, best


def shortest(grid, width, start, goal):
    """Fewest 4-directional steps from start to goal, or -1."""
    n = len(grid)
    dist_f = [-1] * n
    dist_b = [-1] * n
    dist_f[start] = 0
    dist_b[goal] = 0
    seen = bytearray(grid.translate(_SEEN_TABLE))
    seen[start] = 1
    seen[goal] = 2
    front_f = [start]
    front_b = [goal]
    while front_f or front_b:
        if front_f and (not front_b or len(front_f) <= len(front_b)):
            front_f, best = expand(seen, width, front_f, dist_f, dist_b, 1, 2)
        elif front_b:
            front_b, best = expand(seen, width, front_b, dist_b, dist_f, 2, 1)
        else:
            break
        if best:
            return best
    return -1


def solve(data):
    """Parse the whole input at once; return the answers as bytes."""
    lines = data.split(b'\n')
    total = int(lines[0])
    pos = 1
    out = []
    for _ in range(total):
        rows, cols = map(int, lines[pos].split())
        pos += 1
        width = cols + 2
        grid = bytearray(b'#') * ((rows + 2) * width)
        base = pos
        for k in range(rows):
            row = lines[base + k]
            grid[(k + 1) * width + 1:(k + 1) * width + 1 + cols] = row
        pos += rows
        start = grid.find(b'S')
        goal = grid.find(b'E')
        out.append(str(shortest(grid, width, start, goal)).encode())
    return b'\n'.join(out) + b'\n'


def main():
    in_path = None
    out_path = None
    if os.path.isdir('/input'):
        names = os.listdir('/input')
        if names:
            name = names[0]
            in_path = '/input/' + name
            stem = name[:-3] if name.endswith('.in') else name
            out_path = '/output/' + stem + '.out'
    if in_path is not None:
        with open(in_path, 'rb') as f:
            data = f.read()
        os.makedirs('/output', exist_ok=True)
        with open(out_path, 'wb') as f:
            f.write(solve(data))
    else:
        sys.stdout.buffer.write(solve(sys.stdin.buffer.read()))


if __name__ == '__main__':
    main()
