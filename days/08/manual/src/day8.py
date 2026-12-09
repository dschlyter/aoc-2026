import util
from collections import deque, defaultdict
import math
import glob
import shutil
import os
import sys

from util import get

def main():
    if len(sys.argv) > 1 and not str(sys.argv[1]).isdigit():
        run(sys.argv[1])
    else:
        n = None
        if len(sys.argv) > 1 and sys.argv[1].isdigit():
            n = int(sys.argv[1])
        for i, path in enumerate(sorted(glob.glob("input/day8*.txt"), key=lambda f: ("_test" not in f, f))):
            if n is not None and i != n:
                continue
            print("Running file", path)
            run(path)

def run(path):
    file_lines = util.read_input(path)
    for lines in util.list_split(file_lines, "---"):
        p1(lines)
        p2(lines)
        print("===")

def p1(lines):
    seed, start, length = parse(lines)
    N = 1
    while len(seed) < start + length:
        part = seed[N-1:N-1+N]
        seed = seed + part[::-1]
        N += 1

    print(seed[start-1:start-1+length])

def parse(lines):
    seed = lines[0].split()[-1]
    start = int(lines[1].split()[-1])
    length = int(lines[2].split()[-1])
    return seed, start, length

def p2(lines):
    seed, start, length = parse(lines)
    start += 100000000000000
    password = ""
    for i in range(length):
        password += find(seed, start + i - 1)
    print(password)

def find(seed, i):
    if i < len(seed):
        return seed[i]

    # index without seed - 1 indexed
    i2 = i - len(seed) + 1

    # formula for gauss / triangular sum
    # f(N) = (N + 1) * N / 2
    # reverse lookup with equation: 0.5N^2 + 0.5N - K = 0

    iteration = math.ceil([n for n in util.solve_quadratic(0.5, 0.5, -i2) if n >= 0][0])
    last = util.series_sum(iteration)

    # return to zero indexed
    source_index = iteration + (last - i2) - 1
    return find(seed, source_index)


if __name__ == "__main__":
    main()