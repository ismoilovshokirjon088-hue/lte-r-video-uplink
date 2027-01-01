# Manuscript Figure 6: saloon bitrate cap versus strict priority

**Question:** Is strict priority still needed when the saloon cameras are simply capped, the usual alternative to a scheduler?

**Content:** Safety frames within 80 ms against the bitrate cap per saloon camera (0.05-3 Mbit/s) for FCFS and SP, constant frames and IPPP (I/P = 5); (a) ISD 3 km, (b) ISD 1 km; 350 km/h, cab cameras at 3 Mbit/s.

**Command** (from the repository root):
```
python3 fig11_rate_cap_baseline/run.py            # simulate and plot
python3 fig11_rate_cap_baseline/run.py --plot     # re-plot from saved data (figures only)
```

**Outputs** (`fig11_rate_cap_baseline/outputs/`): fig11_rate_cap_baseline.png/.pdf, fig11_rate_cap.csv, run_meta.json.

**Run time:** ~2 min on 4 cores. Seeds 1001-1030; 95% confidence intervals from the t-distribution.
