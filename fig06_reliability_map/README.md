# Manuscript Figure 7: speed x bitrate reliability map

**Question:** Across 150-350 km/h and 0.25-5 Mbit/s per camera at 3 km ISD, where does each scheduler meet 99.9% and how much saloon video gets through?

**Content:** (a) safety frames within 80 ms under SP (nines colour scale) with the 99.9% and 99% boundaries from the speed-pooled share; (b) saloon video delivered under SP; (c) speed-pooled share for SP and FCFS with the min–max band over the nine speeds. Speed homogeneity is tested by chi-square per bitrate (p ≥ 0.165); boundaries 0.73 Mbit/s (CI 0.67–0.80) and 2.02 Mbit/s (CI 1.94–2.09). Extra outputs: fig06_pooled_over_speed.csv, fig06_boundaries.csv.

**Command** (from the repository root):

```
python3 fig06_reliability_map/run.py            # simulate and plot
python3 fig06_reliability_map/run.py --plot     # re-plot from saved data (figures only)
```

**Outputs** (`fig06_reliability_map/outputs/`): fig06_reliability_map.png/.pdf, fig06_reliability_map.csv, fig06_data.npz, run_meta.json (versions, seeds, settings).

**Run time:** ~60 min on 4 cores. Seeds 1001-1030; 95% confidence intervals from the t-distribution.
