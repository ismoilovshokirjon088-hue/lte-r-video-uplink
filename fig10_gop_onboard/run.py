"""Figure 10. Question: do the design points still meet 99.9% when the cameras send real IPPP
groups of pictures (large I frames) and when the onboard terms of Eq. (1) take part of the budget?
Designs at 350 km/h under SP: D1 = ISD 1 km, 3 Mbit/s per camera; D2 = ISD 3 km, 0.5 Mbit/s;
stress case = ISD 3 km, 3 Mbit/s. Traffic: constant frame size (I/P = 1) and IPPP with a 30-frame GOP
and I/P = 3, 5, 10, random GOP phase per camera; I/P = 5 also with the two cab cameras' I frames
aligned (worst case) and staggered by half a GOP. The radio budget is 80 ms minus the onboard delay
T_onb = T_acq + T_agg + T_proc, swept 0-50 ms, evaluated on the same delay samples.
Usage: python fig10_gop_onboard/run.py [--plot]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from common import params as prm, sim, io, plotstyle as ps

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs")
V = prm.v
GOP = 30
DESIGNS = (("D1", 1000.0, 3.0), ("D2", 3000.0, 0.5), ("stress", 3000.0, 3.0))
TRAFFIC = (("cbr", 1, 1.0, "random"), ("ip3", GOP, 3.0, "random"), ("ip5", GOP, 5.0, "random"),
           ("ip10", GOP, 10.0, "random"), ("ip5_aligned", GOP, 5.0, "aligned"),
           ("ip5_staggered", GOP, 5.0, "staggered"))
T_ONB = np.arange(0, 51, 5.0)


def simulate():
    os.makedirs(OUT, exist_ok=True)
    sp = V("speed_stress_kmh"); nh = V("n_hp"); nb = V("n_cam") - nh
    data, rows = {}, []
    for dk, isd, b in DESIGNS:
        for tk, g, r, al in TRAFFIC:
            rs = sim.run_many(sim.load_cfgs(sp, isd, "SP", nh, nb, b * 1e6, b * 1e6,
                                            gop_n=g, ip_ratio=r, gop_align=al))
            key = f"{dk}_{tk}"
            data[key] = np.concatenate([x["delay_hp"] for x in rs])
            for t in T_ONB:
                bud = prm.radio_budget_ms() - t
                per = [np.mean(x["delay_hp"] <= bud) for x in rs]
                m, h = sim.ci95(per)
                rows.append([dk, isd / 1e3, b, tk, t, bud, round(float(np.mean(data[key] <= bud)) * 100, 4),
                             round(h * 100, 4)])
            print(key, [r_[6] for r_ in rows[-len(T_ONB):]], flush=True)
    io.write_csv(os.path.join(OUT, "fig10_reliability.csv"), rows,
                 ["design", "isd_km", "bitrate_mbps", "traffic", "t_onboard_ms", "radio_budget_ms",
                  "safety_within_budget_pct", "ci95_half_pct"])
    np.savez_compressed(os.path.join(OUT, "fig10_data.npz"), **data)
    io.write_meta(OUT, dict(script="fig10_gop_onboard/run.py", seeds=list(V("seeds")), speed_kmh=sp,
                            gop_frames=GOP, designs=DESIGNS, traffic=TRAFFIC))


NINES_CAP = 5.0


def nines(r):
    return -np.log10(np.maximum(1.0 - np.asarray(r, float), 10 ** -NINES_CAP))


def plot():
    import csv
    rows = list(csv.DictReader(open(os.path.join(OUT, "fig10_reliability.csv"))))
    ps.apply(); C = ps.OKABE
    fig, axs = ps.plt.subplots(1, 2, figsize=(ps.WIDTH_FULL, ps.WIDTH_FULL * 0.36), sharey=True,
                               gridspec_kw=dict(wspace=0.08))
    sty = (("cbr", "Constant frame size", C["black"], "-", "o"),
           ("ip3", "I/P = 3", C["sky"], "-", "s"),
           ("ip5", "I/P = 5", C["blue"], "-", "D"),
           ("ip10", "I/P = 10", C["vermillion"], "-", "^"),
           ("ip5_aligned", "I/P = 5, cab I frames aligned", C["purple"], (0, (4, 2)), "v"),
           ("ip5_staggered", "I/P = 5, cab I frames staggered", C["green"], (0, (1, 1.2)), "P"))
    titles = (("D1", "ISD 1 km, 3 Mbit/s per camera"), ("D2", "ISD 3 km, 0.5 Mbit/s per camera"))
    for ax, (dk, ttl) in zip(axs, titles):
        for tk, lab, col, ls, mk in sty:
            rr = [r for r in rows if r["design"] == dk and r["traffic"] == tk]
            x = [float(r["t_onboard_ms"]) for r in rr]; y = [float(r["safety_within_budget_pct"]) / 100 for r in rr]
            ax.plot(x, nines(y), color=col, ls=ls, marker=mk, ms=3.2, lw=1.1, label=lab)
        ax.axhline(3, color=C["grey"], lw=0.8, ls=(0, (4, 3)))
        ax.text(49, 3.08, "99.9% target", ha="right", va="bottom", fontsize=8, color="#4D4D4D")
        ax.set_xlim(-1.5, 51.5); ax.set_xticks(range(0, 51, 10))
        ax.set_xlabel("Onboard delay $T_{acq}+T_{agg}+T_{proc}$ (ms)")
        ax.text(0.98, 0.96, ttl, transform=ax.transAxes, fontsize=8, ha="right", va="top",
                bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="#BFBFBF", lw=0.5))
    yt = [1, 2, 3, 4, 5]
    axs[0].set_yticks(yt); axs[0].set_yticklabels(["90", "99", "99.9", "99.99", "\u226599.999"])
    axs[0].set_ylim(0.45, 5.2)
    axs[0].set_ylabel("Safety frames within budget (%)")
    h, l = axs[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", bbox_to_anchor=(0.5, 0.93), ncol=3, handlelength=2.2, columnspacing=1.2)
    ps.panel_label(axs[0], "(a)"); ps.panel_label(axs[1], "(b)")
    ps.save(fig, OUT, "fig10_gop_onboard")


if __name__ == "__main__":
    if "--plot" not in sys.argv:
        simulate()
    plot()
