#!/usr/bin/env python3
"""split_gfa_components.py IN.gfa OUTDIR [PATH_CHR.tsv]

Split a GFA (S/L/P lines, numeric segment IDs) by weakly connected
component, keeping segment IDs, link order and path order.

Without PATH_CHR.tsv: one GFA per component, named after the contig of its
reference path (chm13#1#chrN[#..] or grch38#1#chrN[#..] -> chrN.gfa), else
comp<K>.gfa.

With PATH_CHR.tsv (path_name<TAB>chromosome, e.g. from the per-chromosome
source GFAs): components are grouped by the chromosome of their paths, one
GFA per chromosome. Every path of a component must map to the same
chromosome, and every component must have a path. A trailing "#<digits>"
that vg adds to path names is ignored when looking names up.

Writes OUTDIR/components.tsv (component, group, segments, links, paths, bp).
"""
import os, re, sys
from array import array

gfa, outdir = sys.argv[1], sys.argv[2]
path_chr = {}
if len(sys.argv) > 3:
    with open(sys.argv[3]) as fh:
        for line in fh:
            n, c = line.rstrip("\n").split("\t")
            path_chr[n] = c
os.makedirs(outdir, exist_ok=True)

# Pass 1: union-find over links.
max_id = 0
with open(gfa) as fh:
    for line in fh:
        if line[0] == "S":
            max_id = max(max_id, int(line.split("\t", 2)[1]))
parent = array("q", range(max_id + 1))
present = bytearray(max_id + 1)

def find(x):
    root = x
    while parent[root] != root:
        root = parent[root]
    while parent[x] != root:
        parent[x], x = root, parent[x]
    return root

with open(gfa) as fh:
    for line in fh:
        if line[0] == "S":
            present[int(line.split("\t", 2)[1])] = 1
        elif line[0] == "L":
            t = line.split("\t", 5)
            a, b = find(int(t[1])), find(int(t[3]))
            if a != b:
                parent[max(a, b)] = min(a, b)

# Components numbered by smallest member ID.
roots = sorted({find(i) for i in range(1, max_id + 1) if present[i]})
comp_of_root = {r: k for k, r in enumerate(roots)}
ncomp = len(roots)
print(f"{ncomp} components", file=sys.stderr)

def lookup_chr(name):
    if name in path_chr:
        return path_chr[name]
    m = re.match(r"^(.*)#\d+$", name)
    if m and m.group(1) in path_chr:
        return path_chr[m.group(1)]
    sys.exit(f"path {name} not in path->chromosome table")

# Name components; with a table, also assign each to a chromosome.
names = [f"comp{k}" for k in range(ncomp)]
group = [None] * ncomp
with open(gfa) as fh:
    for line in fh:
        if line[0] != "P":
            continue
        t = line.split("\t", 3)
        k = comp_of_root[find(int(t[2].split(",", 1)[0][:-1]))]
        f = t[1].split("#")
        if f[0] in ("chm13", "grch38") and len(f) >= 3 and names[k].startswith("comp"):
            names[k] = f[2]
        if path_chr:
            c = lookup_chr(t[1])
            if group[k] is None:
                group[k] = c
            elif group[k] != c:
                sys.exit(f"component {k} has paths on {group[k]} and {c}")
if path_chr:
    if None in group:
        sys.exit(f"{group.count(None)} components have no paths")
    for k in range(ncomp):
        if not names[k].startswith("comp") and names[k] != group[k]:
            sys.exit(f"component {k}: reference contig {names[k]} but paths map to {group[k]}")
else:
    if len(set(names)) != ncomp:
        sys.exit(f"duplicate component names: {names}")
    group = names

# Pass 2: write, one file per group, lines in input order.
gnames = sorted(set(group))
gidx = {g: i for i, g in enumerate(gnames)}
outs = [open(os.path.join(outdir, g + ".gfa"), "w") for g in gnames]
stats = [[0, 0, 0, 0] for _ in range(ncomp)]
for o in outs:
    o.write("H\tVN:Z:1.0\n")
with open(gfa) as fh:
    for line in fh:
        c = line[0]
        if c == "S":
            t = line.split("\t", 3)
            k = comp_of_root[find(int(t[1]))]
            stats[k][0] += 1; stats[k][3] += len(t[2].rstrip("\n"))
        elif c == "L":
            k = comp_of_root[find(int(line.split("\t", 2)[1]))]
            stats[k][1] += 1
        elif c == "P":
            t = line.split("\t", 3)
            ks = {comp_of_root[find(int(s[:-1]))] for s in t[2].split(",")}
            if len(ks) != 1:
                sys.exit(f"path {t[1]} spans components {ks}")
            k = ks.pop(); stats[k][2] += 1
        else:
            continue
        outs[gidx[group[k]]].write(line)
for o in outs:
    o.close()
with open(os.path.join(outdir, "components.tsv"), "w") as fh:
    fh.write("component\tgroup\tsegments\tlinks\tpaths\tbp\n")
    for k in range(ncomp):
        fh.write(f"{names[k]}\t{group[k]}\t" + "\t".join(map(str, stats[k])) + "\n")
