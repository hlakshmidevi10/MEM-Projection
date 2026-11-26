#!/usr/bin/env python3
"""reorder_plines.py IN.gfa ORDER.paths OUT.gfa

Rewrite IN.gfa with its P-lines in the order their names appear in
ORDER.paths (path_extract output of the whole-genome GBZ, i.e. GBWT path
order), so a per-chromosome GBZ built from OUT.gfa keeps the whole-genome
relative sequence order. Trailing "#0" fields that vg appends are ignored
when matching names. Every P-line must appear in ORDER.paths.
"""
import re, sys

norm = lambda s: re.sub(r"(#0)+$", "", s)
src, order_file, out = sys.argv[1:4]
rank = {norm(l.strip()): i for i, l in enumerate(open(order_file)) if l.strip()}
plines = []
with open(src) as fh, open(out, "w") as fo:
    for line in fh:
        if line.startswith("P\t"):
            name = norm(line.split("\t", 2)[1])
            if name not in rank:
                sys.exit(f"path {name} not in {order_file}")
            plines.append((rank[name], line))
        else:
            fo.write(line)
    for _, line in sorted(plines):
        fo.write(line)
