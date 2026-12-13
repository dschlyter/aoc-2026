import re
import sys
import time
import math

from fractions import Fraction

def read_input(filename):
    with open(filename) as file:
        lines = file.read().split("\n")
        if lines[-1] == '':
            lines = lines[:-1]
        return lines


def parse_ints(filename):
    lines = read_input(filename)
    ret = []
    for line in lines:
        ret.append(parse_int_line(line))
    return ret


def parse_int_line(line):
    t = parse_token_line(line, "[^-0-9 ]", " ")
    return list(map(int, t))


def parse_tokens(filename, filter_regex, split_token):
    lines = read_input(filename)
    ret = []
    for line in lines:
        ret.append(parse_token_line(line, filter_regex, split_token))
    return ret


def parse_token_line(line, filter_regex, split_token):
    tokens = re.sub(filter_regex, split_token, line).split(split_token)
    no_empty = list(filter(lambda x: len(x) > 0, tokens))
    return no_empty

# like a reverse printf
# parse("acc = %s %s %d", line) => ["x", "+", 123]
def parse_line(template, line):
    pattern = re.escape(template).replace("%s", r"(\S+)").replace("%d", r"(-?\d+)")
    m = re.fullmatch(pattern, line)
    if not m:
        raise Exception(f"Failed to match: {template} for line {line}")
    return [int(g) if f == "%d" else g
            for g, f in zip(m.groups(), re.findall(r"%[sd]", template))]


def print_states(*sets, flip=False):
    m = {}
    for i in range(len(sets) // 2):
        s = sets[2*i]
        token = sets[2*i+1]
        for coord in s:
            m[coord] = token
    print_state(m, flip)


def print_state(state_map, flip=False):
    if flip:
        new_map = {}
        for k, v in state_map.items():
            (x, y) = k
            new_map[(y, x)] = v
        state_map = new_map

    xmin, xmax, ymin, ymax = sys.maxsize, -sys.maxsize, sys.maxsize, -sys.maxsize
    for k in state_map.keys():
        (y, x) = k
        xmin = min(xmin, x)
        xmax = max(xmax, x)
        ymin = min(ymin, y)
        ymax = max(ymax, y)
    for y in range(ymin, ymax+1):
        for x in range(xmin, xmax+1):
            print(state_map.get((y, x), " "), end="")
        print()


def add(p1, p2):
    return (p1[0] + p2[0], p1[1] + p2[1])

def sub(p1, p2):
    return (p1[0] - p2[0], p1[1] - p2[1])

def neg(p1):
    return (-p1[0], -p1[1])

# gaussian elimination - solve a linear equation system like 2a + 3b = 8, 4a + 1b = 6
# use dicts for sparse rows
# [{'a': 2, 'b': 3, '=': 8}, ...]
def gauss(rows, return_type=float):
    # use fraction to avoid rounding issues
    mat = [{s: Fraction(c) for s, c in row.items()} for row in rows]
    keys = sorted({c for r in rows for c in r if c != '='})
    used_rows = set()
    for pivot in keys:
        pi = None
        for i, r in enumerate(mat):
            if i in used_rows:
                continue
            if r.get(pivot):
                pi = i
                break
        if pi is None:
            continue

        used_rows.add(pi)
        pivot_row = mat[pi]
        div = pivot_row[pivot]
        for col in pivot_row:
            pivot_row[col] /= div
        for i, r2 in enumerate(mat):
            if i == pi or r2.get(pivot, Fraction(0)) == Fraction(0):
                continue
            row_mult = r2[pivot]
            for k in pivot_row.keys():
                r2[k] = r2.get(k, Fraction(0)) - (row_mult * pivot_row[k])
    
    sol = {}
    for r in mat:
        non_zero = [k for k, v in r.items() if v != Fraction(0) and k != '=']
        if len(non_zero) == 1 and '=' in r:
            c = non_zero[0]
            sol[c] = r['='] / r[c]
            if return_type:
                sol[c] = return_type(sol[c])

    return sol

def solve_quadratic(a, b, c):
    d = b*b - 4*a*c
    if d < 0:
        return []
    r = math.sqrt(d)
    return sorted({(-b - r) / (2*a), (-b + r) / (2*a)})

# sum 1..N
def series_sum(n):
    return (n + 1) * n // 2

def get(l: list, i: int, default=None):
    if i < 0 or i >= len(l):
        return default
    return l[i]

def list_split(l, s):
    ret = [[]]
    for e in l:
        if e == s and ret[-1] != []:
            ret.append([])
        else:
            ret[-1].append(e)
    return ret

# credit https://stackoverflow.com/questions/5478351/python-time-measure-function
def timing(f):
    def wrap(*args):
        time1 = time.time()
        ret = f(*args)
        time2 = time.time()
        print('{:s} function took {:.3f} ms'.format(f.__name__, (time2-time1)*1000.0))

        return ret
    return wrap
