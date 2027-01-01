# Manuscript Figure 11: cab-camera bitrate that meets 99.9%

**Question:** Which cab-camera bitrate meets 99.9% once I frames and onboard delay are counted?

**Content:** Cab-camera bitrate at 99.9% (interpolated on the scale of nines) against onboard delay for I/P = 1, 3, 5, 10 at ISD 1, 2 and 3 km; 350 km/h, SP, saloon cameras at 3 Mbit/s.

**Command** (from the repository root):
```
python3 fig12_safety_bitrate_rule/run.py            # simulate and plot
python3 fig12_safety_bitrate_rule/run.py --plot     # re-plot from saved data (figures only)
```

**Outputs** (`fig12_safety_bitrate_rule/outputs/`): fig12_safety_bitrate_rule.png/.pdf, fig12_boundary.csv, fig12_reliability.csv, fig12_max_bitrate.csv, fig12_data.npz, run_meta.json.

**Run time:** ~5 min on 4 cores. Seeds 1001-1030; 95% confidence intervals from the t-distribution.
