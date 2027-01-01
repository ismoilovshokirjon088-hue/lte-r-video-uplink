# Manuscript Figure 5: stress case, both video classes

**Question:** At 350 km/h, 3 km ISD and 48 Mbit/s offered, does strict priority keep safety video inside the 80 ms radio budget, and what happens to saloon video?

**Content:** (a) complementary distribution of the radio-segment delay (safety SP, safety SP constant LOS, safety FCFS, saloon SP); (b) 100% stacked bars: on time / late / not delivered per class and scheduler.

**Command** (from the repository root):

```
python3 fig05_stress_case/run.py            # simulate and plot
python3 fig05_stress_case/run.py --plot     # re-plot from saved data (figures only)
```

**Outputs** (`fig05_stress_case/outputs/`): fig05_stress_case.png/.pdf, fig05_summary.csv, fig05_data.npz, run_meta.json (versions, seeds, settings).

**Run time:** ~1 min on 4 cores. Seeds 1001-1030; 95% confidence intervals from the t-distribution.
