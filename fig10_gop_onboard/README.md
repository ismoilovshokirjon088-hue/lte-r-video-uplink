# Manuscript Figure 10: I frames and onboard delay at the design points

**Question:** Do the design points still meet 99.9% with IPPP groups of pictures and with onboard delay taking part of the budget?

**Content:** Safety share against onboard delay 0-50 ms for constant frames, I/P = 3, 5, 10 and cab I frames aligned or staggered; (a) D1: ISD 1 km, 3 Mbit/s; (b) D2: ISD 3 km, 0.5 Mbit/s; 350 km/h, SP.

**Command** (from the repository root):
```
python3 fig10_gop_onboard/run.py            # simulate and plot
python3 fig10_gop_onboard/run.py --plot     # re-plot from saved data (figures only)
```

**Outputs** (`fig10_gop_onboard/outputs/`): fig10_gop_onboard.png/.pdf, fig10_reliability.csv, fig10_data.npz, run_meta.json.

**Run time:** ~1 min on 4 cores. Seeds 1001-1030; 95% confidence intervals from the t-distribution.
