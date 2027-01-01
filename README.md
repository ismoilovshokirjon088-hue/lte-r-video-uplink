# LTE-R onboard video uplink: strict priority versus FCFS (simulation code)

Code for the simulation results of the manuscript on strict-priority LTE-R uplink scheduling for
onboard video surveillance on high-speed railways, "Sizing Safety Video for the LTE-R Uplink of High-Speed Trains: Strict
Priority, Cell-Edge Coverage and the End-to-End Delay Budget" (Kurbanov, Ismoilov, Yaronova, Ablayeva, Saitov, Merganov;
submitted to MDPI *Telecom*).
It simulates a proposed 900 MHz LTE-R deployment; it contains no field measurements.

## Layout

One folder per figure or table; each has its own `run.py`, a `README.md` with the exact command,
and an `outputs/` folder (PNG at 600 dpi and PDF at the MDPI page width of 18.46 cm, CSV data,
`run_meta.json` with versions and seeds).

| Folder | Manuscript item | Question | Chart | Run time (4 cores) |
|---|---|---|---|---|
| `common/` | shared code: parameters with sources (`params.py`), TTI simulator (`engine.py`), traffic and statistics (`sim.py`), MDPI plot style | – | – | – |
| `table3_parameters/` | Table 3 | parameters and sources | table | seconds |
| `table5_validation/` | Table 5 (S10) | does the queueing core match M/G/1 priority theory, also under overload? | table | ~1 min |
| `fig04_capacity_map/` | Figure 4 (S1) | speed or ISD: what sets capacity? | heat map + line with band | ~3 min |
| `fig05_stress_case/` | Figure 5 (S2) | SP vs FCFS at 350 km/h, both classes | CCDF + stacked bars | ~1 min |
| `table6_stress_summary/` | Table 6 (S2) | stress case at ISD 1/3/5 km | table | ~2 min |
| `fig11_rate_cap_baseline/` | Figure 6 (S3) | does a bitrate cap on the saloon cameras replace SP? | lines | ~2 min |
| `fig06_reliability_map/` | Figure 7 (S4) | where does 99.9% hold over speed x bitrate? | three heat maps | ~60 min |
| `stats_speed_test/` | Sec. 4.4 (S4) | seed-level test of speed homogeneity (Kruskal-Wallis, ANOVA) | table | ~10 min |
| `fig07_cell_border/` | Figure 8 (S5) | handover gap or cell edge? | step histogram + backlog lines | ~5 min |
| `fig08_camera_sizing_map/` | Figure 9 (S6) | safety cameras per carrier | annotated heat maps | ~60 min |
| `fig10_gop_onboard/` | Figure 10 (S7) | do the designs survive I frames and onboard delay? | lines | ~1 min |
| `fig12_safety_bitrate_rule/` | Figure 11 (S8) | which cab-camera bitrate meets 99.9%? | lines | ~5 min |
| `fig09_assumption_sensitivity/` | Figure 12 (S9) | which assumption could change the verdict? | tornado chart | ~2 min |
```
python3 -m pip install -r requirements.txt
python3 fig04_capacity_map/run.py      # likewise for every folder; add --plot to re-plot a figure
```

## Model in brief

- One train, straight track, base stations every ISD (1-5 km), 50 m from the track; geometric
  handover at each cell border with an uplink interruption of 50 ms (TS 36.133 upper value).
- 1 ms TTI. SINR from TR 38.901 RMa path loss with spatially correlated LOS state and shadowing,
  Ricean (LOS, K = 7 dB) or Rayleigh fast fading generated with the Doppler of 877.2 MHz, and a Doppler
  ICI bound. Single train per cell, no co-channel interference, terminal at 31 dBm on all 25 RB.
- Link adaptation: TR 36.942 attenuated Shannon bound (alpha 0.4, max 2.0 bit/s/Hz) applied to the
  SINR measured 4 TTIs earlier, with an outer loop for 10% first-transmission BLER; synchronous HARQ
  (RTT 8 ms, up to 4 transmissions, chase combining).
- Traffic: 16 cameras at 30 frames/s, constant frame size or IPPP with a 30-frame GOP and I/P = 3, 5, 10
  (3 Mbit/s reference; 0.25-5 Mbit/s sweep); 2 cab
  cameras are safety video (HP), 14 saloon cameras other video (BE). PDCP discard 100 ms (HP) and 300 ms (BE).
- Schedulers: strict priority (logical-channel priority: HP queue fills each block first) and FCFS
  (one queue in arrival order), also with the saloon cameras capped.
- Metric: safety-video radio-segment delay from frame generation to decoding at the eNodeB. The target
  is 100 ms end to end (TS 22.289); minus 20 ms for the core network this leaves 80 ms. The onboard
  terms (acquisition, aggregation, processing) are 0 ms in Figures 4-9 and 12 and swept 0-50 ms in
  Figures 10 and 11.
- Speed swept 150-350 km/h in 25 km/h steps (250 km/h fleet maximum, 350 km/h stress case).
- 30 seeds per point (1001-1030), 2 s warm-up discarded, 95% confidence intervals.

Every parameter is listed with its source and status (verified / to_verify / derived / assumption) in
`common/params.py` and `table3_parameters/outputs/table3_parameters.md`.
