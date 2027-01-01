# Manuscript Figure 4: uplink capacity map

**Question:** Which parameter sets the uplink capacity of one 5 MHz carrier: speed or inter-site distance?

**Content:** (a) heat map of full-buffer capacity over speed (150-350 km/h) x ISD (1-5 km); (b) throughput against distance from the serving BS at 350 km/h, 3 km, RMa with LOS probability vs constant LOS.

**Command** (from the repository root):

```
python3 fig04_capacity_map/run.py            # simulate and plot
python3 fig04_capacity_map/run.py --plot     # re-plot from saved data (figures only)
```

**Outputs** (`fig04_capacity_map/outputs/`): fig04_capacity_map.png/.pdf, fig04a_capacity_map.csv, fig04b_throughput_vs_distance.csv, fig04_data.npz, run_meta.json (versions, seeds, settings).

**Run time:** ~3 min on 4 cores. Seeds 1001-1030; 95% confidence intervals from the t-distribution.
