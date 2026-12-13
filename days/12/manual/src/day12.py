import util
from collections import deque, defaultdict
import heapq
import math
import glob
import shutil
import os
import sys

from util import get, parse_line

sys.setrecursionlimit(100_000)

def main():
    if len(sys.argv) > 1 and not str(sys.argv[1]).isdigit():
        run(sys.argv[1])
    else:
        n = None
        if len(sys.argv) > 1 and sys.argv[1].isdigit():
            n = int(sys.argv[1])
        for i, path in enumerate(sorted(glob.glob("input/day12*.txt"), key=lambda f: ("_test" not in f, f))):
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

def parse(lines):
    rooms = {}
    i = 0
    while i < len(lines):
        l = lines[i]
        if l == '':
            i += 1
            continue
        elif "Room" in l:
            [room_id] = parse_line('Room "%s":', l)
            i += 2
            recursive = parse_room(lines, i)
            i += len(recursive) + 1
            mundane = parse_room(lines, i)
            i += len(mundane) + 1
            rooms[room_id] = (recursive, mundane)
            continue
        else:
            raise Exception(f"invalid input on line {i}: {l}")
    return rooms

def parse_room(lines, i):
    room = []
    while i < len(lines):
        l = lines[i]
        if l == '':
            break
        room.append([c for c in l])
        i += 1
    return room

def print_room(board):
    for r in board:
        print("".join(r))

def find_paths(room):
    half = int(len(room) / 2)
    end = len(room) - 1
    exits = [(0, half), (half, end), (end, half), (half, 0)]

    paths = [(i1, i2) for i1 in range(3) for i2 in range(i1+1, 4)]
    ret = {}
    for (i1, i2) in paths:
        e1 = exits[i1]
        e2 = exits[i2]
        q = deque([(e1, 0)])
        seen = set()
        dist = None
        while q:
            (y, x), d = q.popleft()
            if (y, x) == e2:
                dist = d + 1
                break
            if y < 0 or y > end or x < 0 or x > end:
                continue
            if room[y][x] == '#':
                continue
            if (y, x) in seen:
                continue
            seen.add((y, x))
            for dy, dx in [(-1, 0), (0, 1), (1, 0), (0, -1)]:
                y2, x2 = y + dy, x + dx
                q.append(((y2, x2), d+1))
        ret[(i1, i2)] = dist
    return ret

def find_recursive_paths_simple(room, room_conn):
    half = int(len(room) / 2)
    end = len(room) - 1
    # testing shows that even at higher levels, we just exit in the middle anyways
    entrys = [(0, half), (half, end), (end, half), (half)]
    exits = [(-1, half), (half, end+1), (end+1, half), (half, -1)]

    paths = [(i1, i2) for i1 in range(3) for i2 in range(i1+1, 4)]
    ret = dict()
    for (i1, i2) in paths:
        e1 = entrys[i1]
        e2 = exits[i2]
        q = deque([(e1, i1, 0)])
        seen = set()
        dist = None
        while q:
            (y, x), dir, d = q.popleft()
            if (y, x) == e2:
                dist = d
                break
            if y < 0 or y > end or x < 0 or x > end:
                continue
            if (y, x, dir) in seen:
                continue
            seen.add((y, x, dir))
            for exit_dir, (dy, dx) in [(0, (-1, 0)), (1, (0, 1)), (2, (1, 0)), (3, (0, -1))]:
                if exit_dir == dir:
                    continue
                key = min(dir, exit_dir), max(dir, exit_dir)
                cost = room_conn[room[y][x]].get(key)
                if cost is not None:
                    y2, x2 = y + dy, x + dx
                    next_tile_entry_dir = (exit_dir + 2) % 4
                    q.append(((y2, x2), next_tile_entry_dir, d + cost))
        if dist is not None:
            ret[(i1, i2)] = dist
    return ret

def p1(lines):
    print(lines)
    rooms = parse(lines)
    print(rooms)

    base_conn = {}
    for id, room_data in rooms.items():
        print("-")
        print_room(room_data[1])
        base_conn[id] = find_paths(room_data[1])

    # diagnostics
    freq = defaultdict(lambda: 0)
    sols = defaultdict(lambda: [])
    for d in base_conn.values():
        for pair, sol in d.items():
            if sol:
                freq[pair] += 1
                sols[pair].append(sol)
    print(len(rooms), sorted(freq.values()))
    for k, v in sorted(sols.items()):
        print(k, sorted(v), sum(v) / len(v))

    room_conn = [base_conn]
    for level in range(9):
        new_conn = dict()
        for id, room_data in rooms.items():
            new_conn[id] = find_recursive_paths_simple(room_data[0], room_conn[level])
        room_conn.append(new_conn)

        # diagnostics
        freq2 = defaultdict(lambda: 0)
        for d in new_conn.values():
            for pair, sol in d.items():
                if sol:
                    freq2[pair] += 1
        print(f"level {level}:", len(rooms), sorted(freq2.values()))

    # 36 rooms, for each possible connection there are 12 open ones (most connections are not possible)
    # 12 possible connections also apply at a higher level - and door is always in middle
    # dist ranges from 26 to 34
    print(len(room_conn), room_conn[-1]['T'][(1, 3)] - 1)

# old - used to understand the problem
def find_recursive_paths(room, room_conn):
    end = len(room) - 1

    conns = set()
    for entry_dir in range(4):
        # entry is all along the side of the room
        entry_points = []
        for entry in range(len(room)):
            y = entry if entry_dir % 2 == 1 else (0 if entry_dir == 0 else end)
            x = entry if entry_dir % 2 == 0 else (0 if entry_dir == 3 else end)
            entry_points.append((y, x, entry_dir))
        q = deque([(p, 0) for p in entry_points])
        seen = set()
        while q:
            (y, x, dir), d = q.popleft()

            if y < 0 or y > end or x < 0 or x > end:
                exit_dir = (dir + 2) % 4
                if exit_dir != entry_dir:
                    sol = min(entry_dir, exit_dir), max(entry_dir, exit_dir)
                    conns.add(sol)
                continue
            if (y, x, dir) in seen:
                continue
            seen.add((y, x, dir))

            for exit_dir, (dy, dx) in [(0, (-1, 0)), (1, (0, 1)), (2, (1, 0)), (3, (0, -1))]:
                if exit_dir == dir:
                    continue
                key = min(dir, exit_dir), max(dir, exit_dir)
                if key in room_conn[room[y][x]]:
                    y2, x2 = y + dy, x + dx
                    next_tile_entry_dir = (exit_dir + 2) % 4
                    q.append(((y2, x2, next_tile_entry_dir), d+1))
    return conns

def p2(lines):
    # there is no p2
    pass


if __name__ == "__main__":
    main()