#!/usr/bin/env python3
"""check_path_order.py WHOLE_GENOME.paths CHR.paths

Exit 0 if the paths of a per-chromosome GBZ (path_extract output) appear in
the same relative order as in the whole-genome GBZ. merge_tags needs this:
with a different order, tags are misplaced wherever sequences end identically.
Trailing "#0" fields that vg appends are ignored when matching names.
"""
import re, sys

norm = lambda s: re.sub(r"(#0)+$", "", s.strip())
wg = [norm(l) for l in open(sys.argv[1]) if l.strip()]
chrom = [norm(l) for l in open(sys.argv[2]) if l.strip()]
names = set(chrom)
missing = names - set(wg)
if missing:
    sys.exit(f"FAIL: {len(missing)} paths not in {sys.argv[1]}, e.g. {sorted(missing)[0]}")
expected = [p for p in wg if p in names]
for i, (e, c) in enumerate(zip(expected, chrom)):
    if e != c:
        sys.exit(f"FAIL: path {i} is {c}, expected {e}")
print(f"OK: {len(chrom)} paths in whole-genome order")
