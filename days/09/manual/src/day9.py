import util
from collections import deque, defaultdict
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
        for i, path in enumerate(sorted(glob.glob("input/day9*.txt"), key=lambda f: ("_test" not in f, f))):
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
    board = parse(lines)
    print_board(board)
    print("-->")
    fill(board)
    print_board(board)
    print(cost(board))

def parse(lines):
    return [[c for c in r] for r in lines]

def print_board(board):
    for r in board:
        print("".join(r))

DIRS = [(-1, 0), (0, 1), (1, 0), (0, -1)]
CONNS = {(0, 2): '|', (1, 3): '-', (0, 1): 'L', (0, 3): 'J', (1, 2): 'F', (2, 3): '7'}
CONN_DIRS = {v: k for k, v in CONNS.items()}

def fill(board):
    while True:
        added = False
        for y, row in enumerate(board):
            for x, c in enumerate(row):
                if c != ".":
                    continue
                conns = []
                blank_conns = []
                for i, d in enumerate(DIRS):
                    (y2, x2) = util.add((y, x), d)
                    if y2 < 0 or y2 >= len(board) or x2 < 0 or x2 >= len(board[y2]):
                        continue
                    # TODO handle dot in second pass ?
                    if board[y2][x2] == '#':
                        continue
                    elif board[y2][x2] == '.':
                        blank_conns.append(i)
                    else:
                        rev = (i + 2) % 4
                        if rev in CONN_DIRS.get(board[y2][x2]):
                            conns.append(i)
                if len(conns) > 2:
                    raise Exception("more than two connections should never happen")
                if len(conns) < 2:
                    conns += blank_conns
                if len(conns) == 2:
                    board[y][x] = CONNS[tuple(sorted(conns))]
                    added = True
        if not added:
            break

def cost(board):
    ret = 0
    base_cost = {'|': 2, '-': 3, 'F': 5, '7': 7, 'L': 11, 'J': 13}
    for y, row in enumerate(board):
        for x, c in enumerate(row):
            if c == "." or c == '#':
                continue
            ret += base_cost[c] * (1 + x*1000 + y)
    return ret

def p2(lines):
    board = parse(lines)
    fill(board)

    connections = len(board) * len(board[0]) - len([c for r in board for c in r if c == '#'])

    if dfs(board, 0, 0, 3, connections, connections, first=True):
        print("DFS success!")
    print_board(board)
    print(cost(board))

    # 19600 squares
    # 1705 open squares
    # combined: 33M steps - doable?? - but there might be backtracking too?

    # total runtime in the end 2m16s
    # pypy3 segfault :D


min_left = dict(left=30_000)


def dfs(board, y, x, prev_dir, left, total_conns, first=False):
    if board[y][x] == '#':
        return False
        
    if left == 0:
        return True

    if y == 0 and x == 0 and not first:
        return False

    if left < min_left['left']:
        min_left['left'] = left
        print(left)

    # node is already filled in, only one way forward
    if board[y][x] != '.':
        for next_dir in CONN_DIRS[board[y][x]]:
            if next_dir == prev_dir:
                continue
            rev = (next_dir + 2) % 4
            d = DIRS[next_dir]
            (y2, x2) = util.add((y, x), d)
            # TODO ? skip out of bounds check, it can never happen
            return dfs(board, y2, x2, rev, left-1, total_conns)
        raise Exception("Expected to find one direction")

    # if a nearby open connection exists, we must take it since we cannot cut it off
    open_conn = None
    for i in range(4):
        if i == prev_dir:
            continue
        rev = (i + 2) % 4
        d = DIRS[i]
        (y2, x2) = util.add((y, x), d)
        if y2 < 0 or y2 >= len(board) or x2 < 0 or x2 >= len(board[y2]):
            continue
        if board[y2][x2] == '#' or board[y2][x2] == '.':
            continue
        if rev in CONN_DIRS[board[y2][x2]]:
            if open_conn is not None:
                raise Exception("Multiple open conns found")
            open_conn = i

    for i in range(4):
        rev = (i + 2) % 4
        d = DIRS[i]
        (y2, x2) = util.add((y, x), d)
        if i == prev_dir:
            continue
        elif open_conn is not None and i != open_conn:
            continue
        elif y2 < 0 or y2 >= len(board) or x2 < 0 or x2 >= len(board[y2]):
            continue
        elif board[y2][x2] == '#':
            continue
        elif board[y2][x2] != '.' and not rev in CONN_DIRS[board[y2][x2]]:
            continue

        board[y][x] = CONNS[(min(prev_dir, i), max(prev_dir, i))]

        # prune search tree if full conns cannot be reached
        if reachability_check(board, y, x) != total_conns:
            continue

        success = dfs(board, y2, x2, rev, left-1, total_conns)
        if success:
            # abort search, leave board pieces in place
            return True

    # backtrack, restore board state
    board[y][x] = '.'
    return False

def reachability_check(board, y1, x1):
    seen = set()
    stack = [(y1, x1)]
    while stack:
        y, x = stack.pop()
        if (y, x) in seen:
            continue
        seen.add((y, x))

        for i in range(4):
            rev = (i + 2) % 4
            d = DIRS[i]
            (y2, x2) = util.add((y, x), d)
            if y2 < 0 or y2 >= len(board) or x2 < 0 or x2 >= len(board[y2]):
                continue
            if board[y2][x2] == '#':
                continue
            if board[y][x] != '.' and i not in CONN_DIRS[board[y][x]]:
                continue
            if board[y2][x2] != '.' and rev not in CONN_DIRS[board[y2][x2]]:
                continue
            stack.append((y2, x2))

    return len(seen)


if __name__ == "__main__":
    main()