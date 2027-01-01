# Manuscript Figure 12: assumption sensitivity (tornado)

**Question:** Which single modelling assumption could change the stress-case verdict?

**Content:** (a) safety frames within the radio budget on a nines scale, one factor at a time (handover interruption, CSI age, HARQ, BLER target, shadowing, link budget, grant delay, core share, constant LOS, 10 MHz, Poisson arrivals); (b) saloon video delivered.

**Command** (from the repository root):

```
python3 fig09_assumption_sensitivity/run.py            # simulate and plot
python3 fig09_assumption_sensitivity/run.py --plot     # re-plot from saved data (figures only)
```

**Outputs** (`fig09_assumption_sensitivity/outputs/`): fig09_assumption_sensitivity.png/.pdf, fig09_sensitivity.csv, run_meta.json (versions, seeds, settings).

**Run time:** ~2 min on 4 cores. Seeds 1001-1030; 95% confidence intervals from the t-distribution.
