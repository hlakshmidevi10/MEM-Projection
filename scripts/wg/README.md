# Whole-genome index helpers

Helpers for building a whole-genome index chromosome by chromosome and merging the tag arrays with
`merge_tags` (pangenome-index-pvt, branch `merge-tags-wg`).

1. **`split_gfa_components.py graph.gfa chroms/ path_chr.tsv`**: splits the whole-genome GFA
   (`vg convert -fW --no-translation wg.gbz`) into one GFA per chromosome, keeping node IDs.
   `path_chr.tsv` maps each path name to its chromosome (from the per-chromosome source GFAs). All of a
   chromosome's components go into one file. Writes `chroms/components.tsv`.
2. **`reorder_plines.py chroms/chrN.gfa graph.paths out/chrN.gfa`**: puts the P-lines in the
   whole-genome GBZ's path order (`graph.paths` from `path_extract wg.gbz`). This is required: with a
   different order, merged tags are misplaced wherever sequences end identically.
3. Build each chromosome's GBZ with `gfa2gbwt -c --pan-sn -m 1024 --gbz-v1 chrN`, then run
   **`check_path_order.py graph.paths chrN.paths`** on its `path_extract` output. Build tags only if it
   prints `OK`.
