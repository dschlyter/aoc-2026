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
        for path in sorted(glob.glob("input/day4*.txt"), key=lambda f: ("_test" not in f, f)):
            print("Running file", path)
            run(path)

def run(path):
    file_lines = util.read_input(get(sys.argv, 1, path))
    for lines in util.list_split(file_lines, "---"):
        p1(lines)
        p2(lines)
        print("===")

    pat = "roygbv"

def p1(lines):
    count = 0
    for code in lines:
        for l in range(1, len(code)+2):
            if l > len(code):
                raise Exception("no code found for" + code)
            success = True
            for c in range(0, l):
                points = set()
                i = c
                while i < len(code):
                    ch = code[i]
                    if ch != "?":
                        points.add(ch)
                    i += l
                if len(points) > 1:
                    success = False
                    break
            if success:
                count += l
                # print(code, l)
                break
    print(count)

def p2(lines):
    p1(["".join(lines)])
    
if __name__ == "__main__":
    main()