"""Figure 5 (scenario S2, claims C2 and C3). Question: at the stress case (350 km/h, ISD 3 km,
reference load 16 x 3 Mbit/s = 48 Mbit/s), does strict priority keep safety video inside the
radio budget, and what happens to the saloon video?
(a) Complementary CDF of the radio-segment delay of both video classes (lost or discarded frames
    count as infinite delay, so each curve levels off at its non-delivered share).
(b) Fate of the offered traffic per class and scheduler: on time (safety: within the 80 ms radio
    budget; saloon: within its 300 ms bearer budget), late, or not delivered.
Usage: python fig05_stress_case/run.py [--plot]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from common import params as prm, sim, plotstyle as ps, io

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs")
V = prm.v
CASES = (("sp_rma", "SP", 0.0), ("sp_los", "SP", 1.0), ("fcfs_rma", "FCFS", 0.0))


def fate(d, budget):
    d = np.asarray(d, float)
    on = np.mean(d <= budget); nd = np.mean(~np.isfinite(d))
    return on, 1.0 - on - nd, nd


def simulate():
    sp, isd, b = V("speed_stress_kmh"), V("isd_base_m"), V("bitrate_ref_mbps") * 1e6
    nh = V("n_hp"); nb = V("n_cam") - nh
    data, rows = {}, []
    for key, sch, flos in CASES:
        rs = sim.run_many(sim.load_cfgs(sp, isd, sch, nh, nb, b, b, force_los=flos))
        dh = np.concatenate([r["delay_hp"] for r in rs]); db = np.concatenate([r["delay_be"] for r in rs])
        data[key + "_hp"], data[key + "_be"] = dh, db
        m = sim.hp_metrics(dh); per = sim.ci95([sim.hp_metrics(r["delay_hp"])["rel"] for r in rs])
        fh = fate(dh, prm.radio_budget_ms()); fb = fate(db, V("disc_be_ms"))
        rows.append([key, len(dh), round(m["rel"] * 100, 3), round(per[1] * 100, 3), round(m["p95"], 1),
                     m["p999"] if np.isfinite(m["p999"]) else "inf", round(m["mean"], 1),
                     round(fh[2] * 100, 3), round(fb[0] * 100, 2), round(fb[0] * nb * b / 1e6, 3), round(fb[2] * 100, 2)])
        print(key, rows[-1], flush=True)
    io.write_csv(os.path.join(OUT, "fig05_summary.csv"), rows,
                 ["case", "safety_frames", "safety_within_80ms_pct", "ci95_half_pct", "safety_p95_ms",
                  "safety_p99_9_ms", "safety_mean_delivered_ms", "safety_not_delivered_pct",
                  "saloon_on_time_pct", "saloon_on_time_mbps", "saloon_not_delivered_pct"])
    np.savez_compressed(os.path.join(OUT, "fig05_data.npz"), **data)
    io.write_meta(OUT, dict(script="fig05_stress_case/run.py", seeds=list(V("seeds")), speed_kmh=sp, isd_m=isd,
                            bitrate_mbps=b / 1e6, radio_budget_ms=prm.radio_budget_ms()))


def ccdf(d, xmax):
    x = np.sort(np.where(np.isfinite(d), d, xmax * 10))
    return x, 1.0 - np.arange(1, x.size + 1) / x.size


def plot():
    D = np.load(os.path.join(OUT, "fig05_data.npz"))
    bud, xmax = prm.radio_budget_ms(), 1000.0
    ps.apply()
    fig, (ax, bx) = ps.plt.subplots(1, 2, figsize=(ps.WIDTH_FULL, ps.WIDTH_FULL * 0.38),
                                    gridspec_kw=dict(width_ratios=[1, 1.05], wspace=0.55))
    C = ps.OKABE
    sty = (("sp_rma_hp", C["blue"], "-", "Safety, SP"),
           ("sp_los_hp", C["sky"], (0, (1, 1)), "Safety, SP, constant LOS"))
    for key, col, ls, lab in sty:
        x, y = ccdf(D[key], xmax)
        ax.plot(x, np.maximum(y, 1e-6), color=col, ls=ls, label=lab, lw=1.3)
    ax.axvline(bud, color="black", lw=0.6, ls=(0, (4, 3)), zorder=0)
    ax.axhline(1e-3, color=C["grey"], lw=0.7)
    ax.text(5.6, 1.35e-3, "99.9% target", fontsize=8, color="#4D4D4D")
    ax.text(bud * 0.93, 2.2e-6, "Radio budget 80 ms", fontsize=8, ha="right")
    for key in ("fcfs_rma_hp", "sp_rma_be"):  # no frame of these classes is delivered within 300 ms
        d = D[key]; assert np.all(d[np.isfinite(d)] > V("disc_be_ms"))
    ax.text(110, 1e-4, "FCFS safety and\nSP saloon: none\nwithin 300 ms (b)",
            fontsize=8, ha="left", va="center", color="#4D4D4D")
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlim(5, xmax); ax.set_ylim(1e-6, 1.6)
    ax.set_xlabel("Radio-segment delay (ms)"); ax.set_ylabel("Share of frames above the delay")
    ax.legend(loc="lower left", bbox_to_anchor=(0.02, 1.0), ncol=2, handlelength=2.2, columnspacing=1.0)
    # (b) fate of offered traffic
    bud_be = V("disc_be_ms")
    rows = (("sp_rma_hp", bud, "Safety, SP"), ("sp_los_hp", bud, "Safety, SP, constant LOS"),
            ("fcfs_rma_hp", bud, "Safety, FCFS"), ("sp_rma_be", bud_be, "Saloon, SP"),
            ("fcfs_rma_be", bud_be, "Saloon, FCFS"))
    cols = (C["green"], C["orange"], C["vermillion"]); hatch = ("", "", "////")
    labs = ("On time", "Late", "Not delivered")
    ypos = np.arange(len(rows))[::-1].astype(float); ypos[3:] -= 0.5
    for y, (key, bb, _) in zip(ypos, rows):
        f = fate(D[key], bb); left = 0.0
        for k in range(3):
            bx.barh(y, f[k] * 100, left=left, color=cols[k], hatch=hatch[k], edgecolor="white", lw=0.4, height=0.7,
                    label=labs[k] if y == ypos[0] else None)
            if f[k] >= 0.09:
                bx.text(left + f[k] * 50, y, f"{f[k]*100:.1f}", ha="center", va="center", fontsize=8,
                        color="black", bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.9))
            left += f[k] * 100
    bx.set_yticks(ypos); bx.set_yticklabels([r[2] for r in rows])
    bx.set_xlim(0, 100); bx.set_xlabel("Share of offered frames (%)")
    bx.grid(axis="y", visible=False)
    bx.legend(loc="lower center", bbox_to_anchor=(0.45, 1.0), ncol=3, handlelength=1.2, columnspacing=0.9)
    ps.panel_label(ax, "(a)"); ps.panel_label(bx, "(b)")
    ps.save(fig, OUT, "fig05_stress_case")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    if "--plot" not in sys.argv:
        simulate()
    plot()
