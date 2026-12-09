import util
import math
import glob
import shutil
import sys

from util import get

def main():
    if len(sys.argv) > 1:
        run(sys.argv[1])
    else:
        for path in sorted(glob.glob("input/day3*.txt"), key=lambda f: ("_test" not in f, f)):
            print("Running file", path)
            run(path)

def run(path):
    file_lines = util.read_input(get(sys.argv, 1, path))
    for lines in util.list_split(file_lines, "---"):
        p1(lines)
        p2(lines)
        print("===")

def p1(lines):
    count = 0
    ys = len(lines)
    xs = len(lines[0])
    for y1 in range(ys):
        for x1 in range(xs):
            for s in range(1, min(ys-y1, xs-x1)):
                if all(lines[y][x] == "#" for y, x in [(y1, x1), (y1,x1+s), (y1+s,x1), (y1+s,x1+s)]):
                    count += 1

    print(count)

def p2(lines):
    count = 0
    ys = len(lines)
    xs = len(lines[0])
    for y1 in range(ys):
        for x1 in range(xs):
            if lines[y1][x1] != "#":
                continue
            for yd in range(1, max(ys, xs)):
                for xd in range(0, max(ys, xs)):
                    y2, x2 = y1 + yd, x1 + xd
                    y3, x3 = y2 + xd, x2 - yd
                    y4, x4 = y3 - yd, x3 - xd
                    if all(y >= 0 and y < ys and x >= 0 and x < xs and lines[y][x] == "#"
                        for (y, x) in [(y2, x2), (y3, x3), (y4, x4)]):
                        count += 1

    print(count)
    
if __name__ == "__main__":
    main()