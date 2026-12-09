import util
from collections import deque, defaultdict
import math
import glob
import shutil
import sys

from util import get

def main():
    if len(sys.argv) > 1:
        run(sys.argv[1])
    else:
        for path in sorted(glob.glob("input/day6*.txt"), key=lambda f: ("_test" not in f, f)):
            print("Running file", path)
            run(path)

def run(path):
    file_lines = util.read_input(get(sys.argv, 1, path))
    for lines in util.list_split(file_lines, "---"):
        p1(lines)
        p2(lines)
        print("===")

def p1(lines):
    conns = parse(lines)

    corners = [k for k, v in conns.items() if len(v) == 2]
    q = deque(corners)
    seen = set()
    last = ""

    print("corners found", corners)
    while q:
        n = q.popleft()
        if n in seen:
            continue
        seen.add(n)
        last = n
        for n2 in conns[n]:
            q.append(n2)

    print(last)

def parse(lines):
    conns = defaultdict(lambda: [])
    for l in lines:
        node, neigh = l.split("-")
        for node2 in neigh.split(","):
            conns[node].append(node2)
            conns[node2].append(node)
    return conns

def p2(lines):
    conns = parse(lines)
    pos = ((47,30), (29,59), (56,35))
    target = "2026"
    if len(lines) < 25:
        pos = ((11,20), (10,22), (12,20))
        target = "7"

    corners = [k for k, v in conns.items() if len(v) == 2]
    # create arbitrary starting orientation - rest of the grid becomes fixed
    grid = dict()
    grid[(0, 0)] = corners[0]
    grid[(0, 1)] = conns[corners[0]][0]
    grid[(1, 0)] = conns[corners[0]][1]

    added = set(grid.values())
    diagonal = 2
    more_to_add = True
    while more_to_add:
        more_to_add = False
        diagonal_entries = [(i, diagonal-i) for i in range(diagonal+1)]
        # need to fill in center diagonal first before the two ends - otherwise ambigious
        for (y, x) in (diagonal_entries[1:] + diagonal_entries[:1]):
            above = grid.get((y-1, x))
            behind = grid.get((y, x-1))
            ac = set(conns.get(above, []))
            bc = set(conns.get(behind, []))
            if y > 0 and x > 0:
                cand = (ac & bc) - added
            else:
                cand = (ac | bc) - added
            if len(cand) == 1:
                c = next(iter(cand))
                grid[(y, x)] = c
                added.add(c)
                more_to_add = True
        diagonal += 1

    reverse_grid = {v: k for k, v in grid.items()}
    ty, tx = reverse_grid[target]
    distances = [(abs(ty - y), abs(tx - x)) for y, x in [reverse_grid[p] for p in ("1", "2", "3")]]

    for y in range(0, 200):
        for x in range(0, 200):
            success = True
            for i, p in enumerate(pos):
                target_dy, target_dx = distances[i]
                dy = abs(p[0] - y)
                dx = abs(p[1] - x)
                # check both since we don't even attempt to correctly rotate the grid - should be enough for a single solution
                yes = (dy == target_dy and dx == target_dx) or (dx == target_dy and dy == target_dx)
                if not yes:
                    success = False
            if success:
                print(f"{y},{x}")

def distance(start, target, conns):
    q = deque([(start, 0)])
    seen = set()

    while q:
        n, dist = q.popleft()
        if n == target:
            return dist
        if n in seen:
            continue
        seen.add(n)
        for n2 in conns[n]:
            q.append((n2, dist+1))

    return None

if __name__ == "__main__":
    main()