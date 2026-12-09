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
        for i, path in enumerate(sorted(glob.glob("input/day7*.txt"), key=lambda f: ("_test" not in f, f))):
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
    params = parse(lines)
    ans = find(params, "SHOVEL", dict())
    print(ans[0], ans[1], sep=",")

def parse(lines):
    params = defaultdict(lambda: [])
    for l in lines:
        node, ref = l.split(" is ")
        s = ref.split(" ")
        if "at" in ref:
            r = ("at", pos(s[1]))
        elif "from" in ref:
            r = ("from", pos(s[0]), s[2])
        elif "between" in ref:
            r = ("between", s[1], s[3])
        params[node].append(r)
    return params

def pos(s):
    sp = s.split(",")
    return (int(sp[0]), int(sp[1]))

def find(params, node, mem):
    if node in mem:
        return mem[node]

    refs = params[node]

    for r in refs:
        if r[0] == "at":
            return r[1]

    for r in refs:
        if r[0] == "from":
            n2 = find(params, r[2], mem)
            if n2:
                ans = util.add(n2, r[1])
                mem[node] = ans
                return ans
        elif r[0] == "between":
            n2 = find(params, r[1], mem)
            n3 = find(params, r[2], mem)
            if n2 and n3:
                ans = (int((n2[0] + n3[0])/2), int((n2[1] + n3[1])/2))
                mem[node] = ans
                return ans

    # this node cannot be found, don't try next time
    mem[node] = None
    return None

def p2(lines):
    params = parse(lines)

    # split into two separate equation systems - solve each with gauss
    x = []
    y = []
    
    for p, refs in params.items():
        for r in refs:
            if r[0] == "at":
                x.append({p: 1, '=': r[1][0]})
                y.append({p: 1, '=': r[1][1]})
            elif r[0] == "from":
                p2 = r[2]
                d = r[1]
                x.append({p: 1, p2: -1, '=': d[0]})
                y.append({p: 1, p2: -1, '=': d[1]})
            elif r[0] == "between":
                p2 = r[1]
                p3 = r[2]
                x.append({p: 2, p2: -1, p3: -1, '=': 0})
                y.append({p: 2, p2: -1, p3: -1, '=': 0})

    x_sol = util.gauss(x, return_type=int)
    y_sol = util.gauss(y, return_type=int)

    print("Shovel loc (part 1)", x_sol.get("SHOVEL"), y_sol.get("SHOVEL"))
    print(x_sol.get("X"), y_sol.get("X"), sep=",")

if __name__ == "__main__":
    main()