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
        for i, path in enumerate(sorted(glob.glob("input/day11*.txt"), key=lambda f: ("_test" not in f, f))):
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
    acc = 9463
    for l in lines:
        s = l.split()
        if " if " in l:
            v = int(s[-1])
            op = s[-2]
            if op == ">" and acc <= v:
                continue
            if op == "<" and acc >= v:
                continue
        t1 = s[2]
        op = s[3]
        t2 = s[4]
        vals = [acc if t == "acc" else int(t) for t in [t1, t2]]
        if op == "+":
            acc = vals[0] + vals[1]
        elif op == "-":
            acc = vals[0] - vals[1]
        # print(acc, l)
    print(acc)


def p2(lines):
    # test(lines)

    # idea: run program in reverse, it is just addition and subtraction, and keep a set of possibilities that cause 2026 in the end
    # branches can cause two previous values to result in current, track both
    # 89 branches = 2^89 possible values, might not work
    # testing shows large ranges that result in 2026, track and merge the ranges to make it manageable

    pos = [(2026, 2026)]

    for l in reversed(lines):
        new_pos = []
        for (acc2_low, acc2_high) in pos:
            s = l.split()
            t1 = s[2]
            op = s[3]
            t2 = s[4]

            mult = 1
            if t2 == "acc" and op == "-":
                change = int(t1)
                mult = -1
            elif t1 == "acc":
                if op == "+":
                    change = -int(t2)
                else:
                    change = int(t2)
            acc1_v1 = mult * acc2_low + change
            acc1_v2 = mult * acc2_high + change
            acc1_low = min(acc1_v1, acc1_v2)
            acc1_high = max(acc1_v1, acc1_v2)

            if " if " in l:
                v = int(s[-1])
                op = s[-2]
                if op == ">":
                    if acc1_low > v:
                        new_pos.append((acc1_low, acc1_high))
                    elif acc1_high > v:
                        new_pos.append((v+1, acc1_high))
                    if acc2_high <= v:
                        new_pos.append((acc2_low, acc2_high))
                    elif acc2_low <= v:
                        new_pos.append((acc2_low, v))
                elif op == "<":
                    if acc1_high < v:
                        new_pos.append((acc1_low, acc1_high))
                    elif acc1_low < v:
                        new_pos.append((acc1_low, v-1))
                    if acc2_low >= v:
                        new_pos.append((acc2_low, acc2_high))
                    elif acc2_high >= v:
                        new_pos.append((v, acc2_high))
            else:
                new_pos.append((acc1_low, acc1_high))

        merged = []
        for low, high in sorted(new_pos):
            if not merged or low > merged[-1][1] + 1:
                merged.append((low, high))
            else:
                merged[-1] = (min(merged[-1][0], low), max(merged[-1][1], high))
        
        pos = merged
        # print(l, sorted(pos)[:10], len(pos))

    print(sum([v2 - v1 + 1 for v1,v2 in pos]))
    print(len(pos), "ranges")


def test(lines):
    iter = 10
    step = 1
    start = 7157465

    # testing
    # lots of 2026 in sequence
    # 2026 start around 7157465
    # goes on until 130000000000000
    # but some gaps, so not pure range

    for i in range(start, start+iter*step, step):
        acc = i
        for l in lines:
            s = l.split()
            if " if " in l:
                v = int(s[-1])
                op = s[-2]
                if op == ">" and acc <= v:
                    continue
                if op == "<" and acc >= v:
                    continue
            t1 = s[2]
            op = s[3]
            t2 = s[4]
            vals = [acc if t == "acc" else int(t) for t in [t1, t2]]
            if op == "+":
                acc = vals[0] + vals[1]
            elif op == "-":
                acc = vals[0] - vals[1]
        print(i, acc)

if __name__ == "__main__":
    main()