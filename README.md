# Setwalk

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25624492.svg)](https://doi.org/10.5281/zenodo.25624492)

[Try the demo](https://arash-zanganeh.github.io/setwalk/) · [English and Persian lab](https://arash-zanganeh.github.io/setwalk/lab.html) · [Cite Setwalk](#cite-setwalk) · [MIT license](LICENSE)

**Can adding 64 bytes to a row make a cache perform worse?** With nine rows in an eight-way cache, increasing the stride from 4,032 to 4,096 bytes raises the simulated miss count from 9 to 1,152. Adding another 64 bytes brings it back to 9.

[Arash Zanganeh](https://github.com/arash-zanganeh) · Project maintainer · M.Sc. student in Computer Engineering, University of Tehran · [ORCID](https://orcid.org/0009-0002-7171-7319)

## Try the experiment

Download and extract the repository. Open [index.html](index.html) in a browser. Both pages work offline.

1. Keep **9 rows** and **8 ways**. Switch between the three strides and watch which sets receive the nine lines.
2. Select **4,096 bytes**. Change the row count from 9 to 8. All eight lines now fit, so only the first pass misses.
3. Open [lab.html](lab.html) for the extended lab in Persian and English. Choose a stride between 1 and 128 cache lines.

## Reproduce the results

Python 3.10+ standard library. Run from this directory.

```sh
python3 -m unittest -v
python3 reproduce.py
python3 setwalk.py --rows 9 --stride 4032 4096 4160 --csv
python3 setwalk.py --rows 13 --ways 12 --stride 4096 4160
```

On Windows use `py -3` in place of `python3`. Rebuild the deterministic CSV files only with `python3 reproduce.py --write`. Unit tests include 15,120 small grid cases (7 set counts × 4 associativities × 18 row counts × 10 strides × 3 pass counts). The main sweep adds 1,024 configurations under the default mapping with 8 passes. See [the three reference runs](results/main.csv) and [the full sweep](results/sweep.csv).

## Prediction and proof

Assume a cold cache with 64 sets, 8 ways per set, 64-byte lines, true LRU, no prefetch or other traffic. Start at block zero. Visit the first byte of each of N rows, in the same order, P times. Row stride is D positive whole lines. The model uses a fixed synthetic address mapping.

| Stride in bytes | Set sequence for 9 rows | Misses out of 1,152 | Conflict misses |
|---:|---|---:|---:|
| 4,032 | 0, 63, 62, …, 56 | 9 | 0 |
| 4,096 | 0, 0, 0, …, 0 | 1,152 | 1,143 |
| 4,160 | 0, 1, 2, …, 8 | 9 | 0 |

Only 9 distinct lines (576 B of cache-line footprint) are demanded. The address span is much greater. Changing 4,096 to 4,160 increases the row pitch by 1.5625%. The same increment in the first transition makes the result worse.

For S sets, set(i) = (i × D) mod S. The smallest positive period is L = S / gcd(S,D), because S must divide L×D. Writing N = qL + r, the period visits r sets with q+1 lines and L−r with q lines. In a particular set holding k distinct recurrent lines, each line has reuse distance k−1. Every recurring access hits iff k ≤ W. Thus the number of misses is

```
M = N + (P−1) × (r(q+1) I[q+1>W] + (L−r)q I[q>W])
```

I is one for a true statement and zero otherwise. The simulator additionally updates an equal-capacity fully associative LRU shadow on every reference. First references are compulsory. A later target miss that hits in the shadow is classified as conflict, otherwise capacity. Only misses of the target are classified. This convention is documented because different policies can disagree.

## Timing experiment · separate observable

Run the timing experiment in a POSIX environment.

```sh
cc -std=c11 -O2 -Wall -Wextra -pedantic chase.c -o chase
./chase > local.csv
python3 summarize.py < local.csv > local-summary.csv
python3 summarize.py < results/host.csv
```

The recorded run used Linux, GCC 14.2 and CPU 1 via taskset in a hosted environment reporting a Xeon Platinum 8573C. It is an exploratory timing sample. C loads one aligned pointer per row in a dependent ring. All variants reuse one 4096-aligned allocation. Each cell has 24 samples, each after 1,000 warm-up traversals with 120,000 timed traversals. Six counterbalanced stride orders repeat four times. No sample is dropped. Q1 and Q3 use inclusive quartiles. The timed loop includes branch overhead.

| Rows | 4032 B | 4096 B | 4160 B |
|---:|---:|---:|---:|
| 9 | 1.872 | 1.830 | 1.816 |
| 12 | 1.900 | 1.857 | 1.913 |
| 13 | 1.823 | 6.209 | 1.826 |
| 17 | 1.863 | 6.386 | 1.890 |

Median ns per dependent load. At 13 rows the interquartile intervals were 5.691–6.639 ns at 4096 and 1.753–1.950 ns at 4160. The sampled timings separate at 13 rows while the nine-row timings remain close together. Trying 12 ways in the model generates a hypothesis for the knee. Timing alone cannot infer cache associativity or miss counts. Host contention, frequency, address translation, prefetch and real replacement policies remain uncontrolled. The ratio of modeled miss counts cannot be interpreted as a speedup. The C experiment is warm, the Python experiment starts cold. No hardware counters were read.

## Replication challenge

1. Predict what happens at 8, 9, 12 and 13 rows before running either experiment.
2. On another CPU record compiler options, core, line size, reported cache geometry and raw samples. Use allowed hardware counters when possible.
3. Try a shuffled, fixed-seed pointer order against the cyclic ring, hold row count constant, report any contradictions. Do not mix the two datasets.

Have you tried Setwalk on another processor? [Share a replication report](https://github.com/arash-zanganeh/setwalk/issues) with the CPU model, compiler flags, row counts, strides and median times per load. Results that differ from the examples are particularly useful. Please omit hostnames and personal information.

## Cite Setwalk

Setwalk v0.1.0 is an educational study of stride conflicts, padding, LRU replacement and pointer chasing. The measured timings come from a single hosted system. Independent hardware replication and external review remain open.

If you use Setwalk in a course, paper or experiment, please cite the version you used.

> Zanganeh, A. (2026). *Setwalk — Row strides and cache conflicts* (Version 0.1.0) [Computer software]. Zenodo. [https://doi.org/10.5281/zenodo.25624492](https://doi.org/10.5281/zenodo.25624492)

[Citation metadata](CITATION.cff) · [Source repository](https://github.com/arash-zanganeh/setwalk)

### License

Copyright (c) 2026 Arash Zanganeh. Released under the [MIT License](LICENSE).

### Further reading

[Effective Padding of Multi-Dimensional Arrays to Avoid Cache Conflict Misses](https://www.pnnl.gov/publications/effective-padding-multi-dimensional-arrays-avoid-cache-conflict-misses), [nanoBench Cache Analyzer](https://github.com/andreas-abel/nanoBench/tree/master/tools/CacheAnalyzer), [Ripes cache simulator](https://github.com/mortbopet/Ripes/blob/master/docs/cache_sim.md). These resources were consulted for context. No source code or result was imported from them.

## Repeatability check

The archive includes two complete 432-row timing runs. The second run used a rebuilt C binary on CPU 1 of the **same host**. At 9 rows the 4096 vs 4160 medians were 1.9042 vs 1.9132 ns. At 13 rows they were 6.8239 vs 2.1208 ns. The magnitude changed, and the separation between 12 and 13 rows at 4096 bytes persisted. An additional unpinned extraction smoke test printed 4.9967 vs 2.0600 ns at 13 rows. Its full raw data were not retained or pooled. Only the two pinned datasets are included. Both observations describe the same environment.

```sh
python3 summarize.py < results/repeat.csv
```

To verify the original file contents on Linux, run `sha256sum -c SHA256SUMS` from the project directory.
