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
        for path in sorted(glob.glob("input/day2*.txt"), key=lambda f: ("_test" not in f, f)):
            print("===")
            print("Running file", path)
            run(path)

def run(path):
    lines = util.read_input(get(sys.argv, 1, path))
    p1(lines)
    p2(lines)

def p1(lines):
    program = lines[0]
    pat = "roygbv"

    pos = 0
    for inst in program:
        pos += 1
        while pat[pos % len(pat)] != inst:
            pos += 1
    print(pos)

def p2(lines):
    program = lines[0]
    pat = "roygbv"

    new_program = ""
    pos = len(pat)
    while pos > 0:
        c = pat[pos % len(pat)]
        new_program += (c * program.count(c))
        pos -= 1
    print(program, "-->", new_program)
    p1([new_program])
    
if __name__ == "__main__":
    main()