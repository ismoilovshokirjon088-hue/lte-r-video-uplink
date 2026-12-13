# Table 6: stress-case summary

**Question:** Safety and saloon video at 350 km/h and 48 Mbit/s for ISD 1/3/5 km, SP vs FCFS, LOS probability vs constant LOS.

**Content:** Markdown and CSV table with 95% confidence intervals.

**Command** (from the repository root):

```
python3 table6_stress_summary/run.py            # simulate and plot
python3 table6_stress_summary/run.py --plot     # re-plot from saved data (figures only)
```

**Outputs** (`table6_stress_summary/outputs/`): table6_stress_summary.md, table6_stress_summary.csv, run_meta.json (versions, seeds, settings).

**Run time:** ~2 min on 4 cores. Seeds 1001-1030; 95% confidence intervals from the t-distribution.
