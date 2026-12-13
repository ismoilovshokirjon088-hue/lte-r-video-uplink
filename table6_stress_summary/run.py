"""Table 6 (scenarios S2 and S4). Stress-case summary at 350 km/h and the reference load
(16 x 3 Mbit/s) for ISD 1, 3 and 5 km, SP and FCFS, RMa with LOS probability and constant LOS.
Writes outputs/table6_stress_summary.csv and table6_stress_summary.md.
Usage: python table6_stress_summary/run.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from common import params as prm, sim, io

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs")
V = prm.v


def fmt(x, d=1):
    return "∞" if not np.isfinite(x) else f"{x:.{d}f}"


def main():
    os.makedirs(OUT, exist_ok=True)
    sp, b = V("speed_stress_kmh"), V("bitrate_ref_mbps") * 1e6
    nh = V("n_hp"); nb = V("n_cam") - nh
    bud, bud_be = prm.radio_budget_ms(), V("disc_be_ms")
    rows, md = [], []
    for isd in V("isd_m"):
        for ch, flos in (("RMa, LOS probability", 0.0), ("RMa, constant LOS", 1.0)):
            for sch in ("SP", "FCFS"):
                rs = sim.run_many(sim.load_cfgs(sp, isd, sch, nh, nb, b, b, force_los=flos))
                dh = np.concatenate([r["delay_hp"] for r in rs]); db = np.concatenate([r["delay_be"] for r in rs])
                rel, ci = sim.ci95([float(np.mean(r["delay_hp"] <= bud)) for r in rs])
                m = sim.hp_metrics(dh)
                be_thr, be_ci = sim.ci95([r["thr_be_bps"] / 1e6 for r in rs])
                be_ot = float(np.mean(db <= bud_be)) * 100; be_nd = float(np.mean(~np.isfinite(db))) * 100
                hp_nd = float(np.mean(~np.isfinite(dh))) * 100
                rel_all = float(np.mean(dh <= bud)) * 100
                row = [isd / 1e3, ch, sch, round(rel_all, 3), round(ci * 100, 3), m["p95"], m["p999"], round(hp_nd, 3),
                       round(be_thr, 3), round(be_ci, 3), round(be_ot, 2), round(be_nd, 2)]
                rows.append(row); print(row, flush=True)
                md.append(f"| {isd/1e3:.0f} | {ch} | {sch} | {rel_all:.3f} ± {ci*100:.2f} | {fmt(m['p95'])} | {fmt(m['p999'])} | "
                          f"{hp_nd:.2f} | {be_thr:.2f} ± {be_ci:.2f} | {be_ot:.1f} | {be_nd:.1f} |")
    io.write_csv(os.path.join(OUT, "table6_stress_summary.csv"), rows,
                 ["isd_km", "channel", "scheduler", "safety_within_80ms_pct", "ci95_half_pct", "safety_p95_ms",
                  "safety_p99_9_ms", "safety_not_delivered_pct", "saloon_delivered_mbps", "saloon_ci95_half_mbps",
                  "saloon_on_time_pct", "saloon_not_delivered_pct"])
    hdr = ("| ISD (km) | Channel | Scheduler | Safety within 80 ms (%) | Safety P95 (ms) | Safety P99.9 (ms) | "
           "Safety not delivered (%) | Saloon delivered (Mbit/s) | Saloon within 300 ms (%) | Saloon not delivered (%) |\n"
           "|---|---|---|---|---|---|---|---|---|---|\n")
    with open(os.path.join(OUT, "table6_stress_summary.md"), "w") as f:
        f.write(hdr + "\n".join(md) + "\n")
    io.write_meta(OUT, dict(script="table6_stress_summary/run.py", seeds=list(V("seeds")), speed_kmh=sp,
                            bitrate_mbps=b / 1e6, radio_budget_ms=bud))


if __name__ == "__main__":
    main()
