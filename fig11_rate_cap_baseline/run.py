"""Figure 11. Question: is strict priority still needed when the operator simply caps the saloon
cameras' bitrate, the usual alternative to a scheduler? Stress case 350 km/h, ISD 3 km, two cab
cameras at 3 Mbit/s, ISD 1 and 3 km; the fourteen saloon cameras are capped at 0.05-3 Mbit/s each. FCFS and SP,
with constant frame size and with IPPP (30-frame GOP, I/P = 5). Outputs per point: safety frames
within the 80 ms radio budget and saloon video delivered (any delay, and within its 300 ms timer).
Usage: python fig11_rate_cap_baseline/run.py [--plot]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from common import params as prm, sim, io, plotstyle as ps

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs")
V = prm.v
CAPS = (0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.4, 0.5, 1.0, 2.0, 3.0)
TRAFFIC = (("cbr", 1, 1.0), ("ip5", 30, 5.0))
ISDS = (1000.0, 3000.0)


def simulate():
    os.makedirs(OUT, exist_ok=True)
    sp = V("speed_stress_kmh")
    nh = V("n_hp"); nb = V("n_cam") - nh; bh = V("bitrate_ref_mbps")
    rows = []
    for isd in ISDS:
     for tk, g, r in TRAFFIC:
        for sch in ("FCFS", "SP"):
            for c in CAPS:
                rs = sim.run_many(sim.load_cfgs(sp, isd, sch, nh, nb, bh * 1e6, c * 1e6, gop_n=g, ip_ratio=r))
                per = [np.mean(x["delay_hp"] <= prm.radio_budget_ms()) for x in rs]
                m, h = sim.ci95(per)
                be_any = float(np.mean([x["thr_be_bps"] for x in rs])) / 1e6
                be_ot = float(np.mean([np.mean(x["delay_be"] <= V("disc_be_ms")) for x in rs])) * nb * c
                rows.append([isd / 1e3, tk, sch, c, round(nh * bh + nb * c, 2), round(m * 100, 4), round(h * 100, 4),
                             round(be_any, 3), round(be_ot, 3)])
                print(rows[-1], flush=True)
    io.write_csv(os.path.join(OUT, "fig11_rate_cap.csv"), rows,
                 ["isd_km", "traffic", "scheduler", "saloon_cap_mbps", "offered_total_mbps", "safety_within_80ms_pct",
                  "ci95_half_pct", "saloon_delivered_mbps", "saloon_within_300ms_mbps"])
    io.write_meta(OUT, dict(script="fig11_rate_cap_baseline/run.py", seeds=list(V("seeds")), speed_kmh=sp,
                            isd_m=ISDS, caps_mbps=CAPS, traffic=TRAFFIC))


NINES_CAP = 5.0


def nines(r):
    return -np.log10(np.maximum(1.0 - np.asarray(r, float), 10 ** -NINES_CAP))


def plot():
    import csv
    rows = list(csv.DictReader(open(os.path.join(OUT, "fig11_rate_cap.csv"))))
    ps.apply(); C = ps.OKABE
    fig, axs = ps.plt.subplots(1, 2, figsize=(ps.WIDTH_FULL, ps.WIDTH_FULL * 0.36), sharey=True,
                               gridspec_kw=dict(wspace=0.08))
    sty = (("SP", "cbr", "SP, constant frame size", C["blue"], "-", "o"),
           ("SP", "ip5", "SP, I/P = 5", C["blue"], (0, (4, 2)), "D"),
           ("FCFS", "cbr", "FCFS, constant frame size", C["vermillion"], "-", "s"),
           ("FCFS", "ip5", "FCFS, I/P = 5", C["vermillion"], (0, (4, 2)), "^"))
    cap_mbps = {1.0: 8.95, 3.0: 8.71}
    for ax, isd in zip(axs, (3.0, 1.0)):
        for sch, tk, lab, col, ls, mk in sty:
            rr = [r for r in rows if float(r["isd_km"]) == isd and r["scheduler"] == sch and r["traffic"] == tk]
            x = [float(r["saloon_cap_mbps"]) for r in rr]; y = [float(r["safety_within_80ms_pct"]) / 100 for r in rr]
            ax.plot(x, nines(y), color=col, ls=ls, marker=mk, ms=3.2, lw=1.1, label=lab)
        xc = (cap_mbps[isd] - 6.0) / 14.0
        ax.axvline(xc, color="black", lw=0.6, ls=(0, (1, 1.5)))
        ax.axhline(3, color=C["grey"], lw=0.8, ls=(0, (4, 3)))
        ax.text(2.9, 3.08, "99.9% target", ha="right", va="bottom", fontsize=8, color="#4D4D4D")
        ax.set_xscale("log"); ax.set_xlim(0.045, 3.3)
        ax.set_xticks([0.05, 0.1, 0.2, 0.5, 1, 2, 3]); ax.set_xticklabels(["0.05", "0.1", "0.2", "0.5", "1", "2", "3"])
        ax.set_xlabel("Bitrate per saloon camera (Mbit/s)")
        ax.text(0.98, 0.5, f"ISD {isd:.0f} km", transform=ax.transAxes, fontsize=8, ha="right", va="center",
                bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="#BFBFBF", lw=0.5))
    axs[0].set_yticks([0, 1, 2, 3, 4, 5]); axs[0].set_yticklabels(["0", "90", "99", "99.9", "99.99", "\u226599.999"])
    axs[0].set_ylim(-0.15, 5.2); axs[0].set_ylabel("Safety frames within 80 ms (%)")
    h, l = axs[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", bbox_to_anchor=(0.5, 0.93), ncol=4, handlelength=2.2, columnspacing=1.0)
    ps.panel_label(axs[0], "(a)"); ps.panel_label(axs[1], "(b)")
    ps.save(fig, OUT, "fig11_rate_cap_baseline")


if __name__ == "__main__":
    if "--plot" not in sys.argv:
        simulate()
    plot()
