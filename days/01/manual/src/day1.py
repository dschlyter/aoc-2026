import util
import math
import sys

from util import get

def main():
    lines = util.read_input(get(sys.argv, 1, "input/day1.txt"))
    p1(lines)
    p2(lines)

def p1(lines, reverse=True):
    c = dict()
    for l in lines:
        n = int(l)
        c[n] = c.get(n, 0) + 1
    t = [(v, k) for k, v in c.items()]
    t = sorted(t, reverse=reverse)
    print(t[0:3])
    ans = math.prod([k for (v, k) in t[0:3]])
    print(ans)
    

def p2(lines):
    p1(lines, reverse=False)
    
if __name__ == "__main__":
    main()