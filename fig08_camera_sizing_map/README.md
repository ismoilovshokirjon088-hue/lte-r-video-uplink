# Manuscript Figure 9: safety cameras per carrier

**Question:** How many of the 16 cameras can one carrier serve as safety video at 99.9% within 80 ms, per ISD and bitrate, at 350 km/h?

**Content:** (a) RMa with LOS probability; (b) constant LOS; integer cell labels, line around the cells that support the 2-camera baseline. Speed check at 150 and 250 km/h in fig08_speed_check.csv. Eight is a true maximum (nine cameras at 1 Mbit/s fail), not a search cap. Constant LOS at 1 km and 4 Mbit/s gives one camera because of the handover rate (every 10.3 s): two cameras reach 99.897% at 1 km and rise monotonically to 99.979% at 5 km (fig08_tests.csv).

**Command** (from the repository root):

```
python3 fig08_camera_sizing_map/run.py            # simulate and plot
python3 fig08_camera_sizing_map/run.py --plot     # re-plot from saved data (figures only)
```

**Outputs** (`fig08_camera_sizing_map/outputs/`): fig08_camera_sizing_map.png/.pdf, fig08_max_hp_cameras.csv, fig08_tests.csv, fig08_speed_check.csv, fig08_data.npz, run_meta.json (versions, seeds, settings).

**Run time:** ~60 min on 4 cores. Seeds 1001-1030; 95% confidence intervals from the t-distribution.
