import util
from collections import deque
import math
import glob
import shutil
import sys

from util import get

def main():
    if len(sys.argv) > 1:
        run(sys.argv[1])
    else:
        for path in sorted(glob.glob("input/day5*.txt"), key=lambda f: ("_test" not in f, f)):
            print("Running file", path)
            run(path)

def run(path):
    file_lines = util.read_input(get(sys.argv, 1, path))
    for lines in util.list_split(file_lines, "---"):
        p1(lines)
        p2(lines)
        print("===")

def p1(lines):
    ops = lines[0].split(" ")

    nums = search("0", ops, 3)

    print(sum(map(int, nums)))

def search(value, ops, steps):
    ret = {value}
    if steps > 0:
        for o in ops:
            v2 = do_op(value, o)
            ret.add(v2)
            ret |= search(v2, ops, steps-1)

    return ret

def p2(lines):
    ops = lines[0].split(" ")

    q = deque(["0"])
    seen = set()
    c = 0
    while q:
        n = q.pop()
        c += 1
        if n in seen:
            continue
        seen.add(n)
        for o in ops:
            n2 = do_op(n, o)
            if len(n2) <= 4:
                q.append(n2)

    print(sum(map(int, seen)))

def do_op(value: str, op):
    if op == "[oct]":
        return oct(int(value))[2:]
    elif op == "[bksp]":
        if len(value) <= 1:
            return "0"
        else:
            return value[:-1]

    n = "".join(filter(str.isdigit, op))
    if "*" in op:
        return str(int(value) * int(n))
    elif "/" in op:
        return str(math.floor(int(value) / int(n)))
    elif "->" in op:
        n1 = n[0]
        n2 = n[1]
        return value.replace(n1, n2)
    elif op == f"[{n}]":
        return (value + str(n)).lstrip("0")
    else:
        raise Exception("Unsupported operation: "+op)
    
if __name__ == "__main__":
    main()