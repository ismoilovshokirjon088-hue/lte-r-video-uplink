# Section 4.4: seed-level test of speed homogeneity

**Question:** Does train speed change the safety share of Figure 7 when the seed, not the frame, is the unit of replication?

**Content:** Kruskal-Wallis and one-way ANOVA over the nine speeds on the 30 per-seed safety shares at each bitrate (SP, ISD 3 km).

**Command** (from the repository root):
```
python3 stats_speed_test/run.py
```

**Outputs** (`stats_speed_test/outputs/`): speed_homogeneity.csv, per_seed_shares.npz.

**Run time:** ~10 min on 4 cores. Seeds 1001-1030; 95% confidence intervals from the t-distribution.
