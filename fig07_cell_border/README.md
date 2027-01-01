# Manuscript Figure 8: safety video across the cell border

**Question:** Where along the cell do safety frames miss the budget: in the handover gap or in the cell-edge channel?

**Content:** the bottom tick of (a), labelled 0, stands for bins with no late or lost frame on the log axis. (a) share of safety frames late or lost against time from the nearest cell border (250 ms bins), with and without the 50 ms interruption and with constant LOS; (b) mean TAT backlog of the saloon and safety queues.

**Command** (from the repository root):

```
python3 fig07_cell_border/run.py            # simulate and plot
python3 fig07_cell_border/run.py --plot     # re-plot from saved data (figures only)
```

**Outputs** (`fig07_cell_border/outputs/`): fig07_cell_border.png/.pdf, fig07_summary.csv, fig07_data.npz, run_meta.json (versions, seeds, settings).

**Run time:** ~5 min on 4 cores. Seeds 1001-1030; 95% confidence intervals from the t-distribution.
