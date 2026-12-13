import util
from collections import deque, defaultdict
import heapq
import math
import glob
import shutil
import os
import sys

from util import get

sys.setrecursionlimit(100_000)

def main():
    if len(sys.argv) > 1 and not str(sys.argv[1]).isdigit():
        run(sys.argv[1])
    else:
        n = None
        if len(sys.argv) > 1 and sys.argv[1].isdigit():
            n = int(sys.argv[1])
        for i, path in enumerate(sorted(glob.glob("input/day10*.txt"), key=lambda f: ("_test" not in f, f))):
            if n is not None and i != n:
                continue
            print("Running file", path)
            run(path)

def run(path):
    file_lines = util.read_input(path)
    for lines in util.list_split(file_lines, "---"):
        p1(lines)
        p2(lines)
        print("---")

def p1(lines):
    maps = parse(lines)
    ans = []
    for m_i, m in enumerate(maps):
        print()
        print_board(m)
        inst = 0
        for y, r in enumerate(m):
            for x, c in enumerate(r):
                if c == '@':
                    sol = bfs(m, y, x)
                    print("map", m_i, "found shelter in", sol)
                    inst += sol
        ans.append(inst)
    print(math.prod(ans))

def parse(lines):
    maps = [[]]
    for r in lines:
        if r == '':
            maps.append([])
            continue
        maps[-1].append([c for c in r])
    return maps

def print_board(board):
    for r in board:
        print("".join(r))

DIRS = [(-1, 0), (0, 1), (1, 0), (0, -1)]

def bfs(board, y, x):
    q = deque([(y, x, 0)])
    seen = set()
    while q:
        y, x, c = q.popleft()
        if (y, x) in seen:
            continue
        seen.add((y, x))
        if board[y][x] == '#':
            continue
        if board[y][x] == 'S':
            return c
        for i, d in enumerate(DIRS):
            (y2, x2) = util.add((y, x), d)
            q.append((y2, x2, c+1))

    raise Exception("Found no shelter")

def p2(lines):
    maps = parse(lines)
    ans = []
    for m_i, m in enumerate(maps):
        pos = []
        s_pos = []
        for y, r in enumerate(m):
            for x, c in enumerate(r):
                if c == '@':
                    pos.append((y, x))
                if c == 'S':
                    s_pos.append((y, x))

        dist_marks = [[9000] * len(m[0]) for _ in range(len(m))]
        for p in s_pos:
            bfs_mark(m, dist_marks, p[0], p[1])

        sol = bfs2(m, dist_marks, pos)
        print("map", m_i, "found shelter in", sol)
        ans.append(sol)

    print(math.prod(ans))

def bfs_mark(board, marks, y, x):

    q = deque([(y, x, 0)])
    while q:
        y, x, c = q.popleft()
        if marks[y][x] < 9000:
            continue
        marks[y][x] = c
        if board[y][x] == '#':
            continue
        for i, d in enumerate(DIRS):
            (y2, x2) = util.add((y, x), d)
            q.append((y2, x2, c+1))

def bfs2(board, dist_marks, pos):
    # board 2 has 12 robots 16^12 = 281474976710656 states
    # use A* prio queue to pick good moves first
    pq = []
    heapq.heappush(pq, (0, pos, 0))
    seen = set()
    while pq:
        prio, p, c = heapq.heappop(pq)
        key = tuple(p)
        if key in seen:
            continue
        seen.add(key)
        if all([board[y][x] == 'S' for (y, x) in p]):
            return c
        for i, d in enumerate(DIRS):
            new_pos = []
            for y, x in p:
                (y2, x2) = util.add((y, x), d)
                if board[y2][x2] == '#':
                    new_pos.append((y, x))
                else:
                    new_pos.append((y2, x2))
            goal_dist = 0
            for y, x in new_pos:
                goal_dist = max(goal_dist, dist_marks[y][x])

            # post-solution claude feedback: by not overestimating (max instead of sum) - A* is a lot faster (and possibly more correct)
            heapq.heappush(pq, ((c+1 + goal_dist), new_pos, c+1))

    print(len(seen))
    raise Exception("Found no shelter")

if __name__ == "__main__":
    main()