import os
from itertools import repeat
from operator import lshift, or_


def solve(data):
    nums = list(map(int, data.split()))
    if not nums:
        return "-1"
    n = nums[0]
    if n <= 1:
        return "0"
    if nums[1] < n - 1:
        return "-1"

    # Pack each edge into one integer (weight << 32) | (u << 16) | v.
    # Vertices are below 50000 < 2**16, so the fields never overlap and
    # sorting the packed integers sorts by weight first.  Building the
    # list with map/operator keeps the packing loop in C, and sorting a
    # list of ints is markedly faster than sorting (weight, u, v) tuples.
    uv = list(map(or_, map(lshift, nums[2::3], repeat(16)), nums[3::3]))
    edges = list(map(or_, map(lshift, nums[4::3], repeat(32)), uv))
    del nums, uv
    edges.sort()

    # Union-find with the component size stored as a negative number at
    # the root: parent[root] == -size, parent[child] == its parent.
    parent = [-1] * n
    total = 0
    taken = 0
    need = n - 1

    for x in edges:
        ru = (x >> 16) & 65535
        rv = x & 65535
        # Find roots with path halving (iterative: no recursion limit).
        while parent[ru] >= 0:
            p = parent[ru]
            gp = parent[p]
            if gp >= 0:
                parent[ru] = gp
            ru = p
        while parent[rv] >= 0:
            p = parent[rv]
            gp = parent[p]
            if gp >= 0:
                parent[rv] = gp
            rv = p
        if ru == rv:
            continue
        # Union by size: the more negative root is the larger component.
        if parent[ru] > parent[rv]:
            ru, rv = rv, ru
        parent[ru] += parent[rv]
        parent[rv] = ru
        total += x >> 32
        taken += 1
        if taken == need:
            return str(total)
    return "-1"


def main():
    name = os.listdir(os.environ.get("MAKEFUN_INPUT_DIR", "/input"))[0]
    with open(os.environ.get("MAKEFUN_INPUT_DIR", "/input") + "/" + name, "rb") as f:
        data = f.read()
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output") + "/" + out_name, "w") as f:
        f.write(solve(data) + "\n")


if __name__ == "__main__":
    main()
