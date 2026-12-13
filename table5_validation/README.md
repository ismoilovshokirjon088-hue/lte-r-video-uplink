# Table 5: validation against priority queueing theory

Scenario S7. Fixed capacity 9 Mbit/s, Poisson frame arrivals, no channel, HARQ errors, handover, grant or decoding delay. Mean sojourn times against preemptive-resume M/G/1 priority theory (the scheduler is preemptive-resume at TTI granularity) and Pollaczek-Khinchine for FCFS. Differences stay within about one TTI (1 ms).

Run from the repository root:

```
python3 table5_validation/run.py
```

Outputs in `outputs/`: validation.csv, run_meta.json.
