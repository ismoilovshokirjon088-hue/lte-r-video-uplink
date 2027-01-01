"""Figure 12. Question: which cab-camera bitrate meets 99.9% once I frames and onboard delay are
counted? 350 km/h, SP, two cab cameras at 0.25-3 Mbit/s each, fourteen saloon cameras at the
3 Mbit/s reference (the uplink stays overloaded); ISD 1, 2 and 3 km; IPPP with a 30-frame GOP and
I/P = 1 (constant frame size), 3, 5 and 10, random GOP phase. For each onboard delay 0-50 ms the
largest tested bitrate whose safety share meets 99.9% is reported.
Usage: python fig12_safety_bitrate_rule/run.py [--plot]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from common import params as prm, sim, io, plotstyle as ps

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs")
V = prm.v
ISDS = (1000.0, 2000.0, 3000.0)
RATIOS = (1.0, 3.0, 5.0, 10.0)
RATES = (0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 2.0, 2.5, 3.0)
T_ONB = np.arange(0, 51, 5.0)


def simulate():
    os.makedirs(OUT, exist_ok=True)
    sp = V("speed_stress_kmh"); nh = V("n_hp"); nb = V("n_cam") - nh; bb = V("bitrate_ref_mbps")
    rows, rule = [], []
    rel = np.zeros((len(ISDS), len(RATIOS), len(RATES), T_ONB.size))
    for a, isd in enumerate(ISDS):
        for c, r in enumerate(RATIOS):
            for k, b in enumerate(RATES):
                rs = sim.run_many(sim.load_cfgs(sp, isd, "SP", nh, nb, b * 1e6, bb * 1e6,
                                                gop_n=30 if r > 1 else 1, ip_ratio=r))
                d = np.concatenate([x["delay_hp"] for x in rs])
                for t_i, t in enumerate(T_ONB):
                    bud = prm.radio_budget_ms() - t
                    rel[a, c, k, t_i] = np.mean(d <= bud)
                    m, h = sim.ci95([np.mean(x["delay_hp"] <= bud) for x in rs])
                    rows.append([isd / 1e3, r, b, t, round(rel[a, c, k, t_i] * 100, 4), round(h * 100, 4)])
                print(isd, r, b, np.round(rel[a, c, k, [0, 2, 4, 6, 10]] * 100, 3), flush=True)
            for t_i, t in enumerate(T_ONB):
                ok = [RATES[k] for k in range(len(RATES)) if rel[a, c, k, t_i] >= 0.999]
                rule.append([isd / 1e3, r, t, max(ok) if ok else 0.0])
    io.write_csv(os.path.join(OUT, "fig12_reliability.csv"), rows,
                 ["isd_km", "ip_ratio", "cab_bitrate_mbps", "t_onboard_ms", "safety_within_budget_pct", "ci95_half_pct"])
    io.write_csv(os.path.join(OUT, "fig12_max_bitrate.csv"), rule,
                 ["isd_km", "ip_ratio", "t_onboard_ms", "max_cab_bitrate_mbps_at_99_9"])
    np.savez_compressed(os.path.join(OUT, "fig12_data.npz"), rel=rel, isds=ISDS, ratios=RATIOS, rates=RATES, t_onb=T_ONB)
    io.write_meta(OUT, dict(script="fig12_safety_bitrate_rule/run.py", seeds=list(V("seeds")), speed_kmh=sp,
                            saloon_mbps=bb, gop_frames=30))


def boundary(rel_row, rates):
    """Bitrate at which the safety share crosses 99.9%, interpolated linearly in nines between the
    tested bitrates (first crossing from the lowest bitrate). 0 if the lowest tested bitrate already
    misses; the highest tested bitrate if none misses."""
    n = -np.log10(np.maximum(1 - np.asarray(rel_row, float), 1e-5))
    if n[0] < 3:
        return 0.0
    for k in range(1, len(n)):
        if n[k] < 3:
            return float(rates[k - 1] + (3 - n[k - 1]) * (rates[k] - rates[k - 1]) / (n[k] - n[k - 1]))
    return float(rates[-1])


def plot():
    D = np.load(os.path.join(OUT, "fig12_data.npz"))
    rel, rates, t_onb, isds, ratios = D["rel"], D["rates"], D["t_onb"], D["isds"], D["ratios"]
    rows = []
    for a, isd in enumerate(isds):
        for c, r in enumerate(ratios):
            for i, t in enumerate(t_onb):
                rows.append([isd / 1e3, r, t, round(boundary(rel[a, c, :, i], rates), 3)])
    io.write_csv(os.path.join(OUT, "fig12_boundary.csv"), rows,
                 ["isd_km", "ip_ratio", "t_onboard_ms", "cab_bitrate_at_99_9_mbps_interpolated"])
    ps.apply(); C = ps.OKABE
    fig, axs = ps.plt.subplots(1, 3, figsize=(ps.WIDTH_FULL, ps.WIDTH_FULL * 0.32), sharey=True,
                               gridspec_kw=dict(wspace=0.08))
    sty = {1.0: ("Constant frame size", C["black"], "-", "o"), 3.0: ("I/P = 3", C["sky"], "-", "s"),
           5.0: ("I/P = 5", C["blue"], (0, (4, 2)), "D"), 10.0: ("I/P = 10", C["vermillion"], (0, (1, 1.2)), "^")}
    for ax, (a, isd) in zip(axs, enumerate(isds)):
        for c, r in enumerate(ratios):
            lab, col, ls, mk = sty[float(r)]
            b = np.array([boundary(rel[a, c, :, i], rates) for i in range(t_onb.size)])
            ok = b > 0
            ax.plot(t_onb[ok], b[ok], color=col, ls=ls, marker=mk, ms=3.2, lw=1.1, label=lab)
        ax.axhspan(0, rates[0], color="#E5E5E5", lw=0, zorder=0)
        ax.axhline(rates[-1], color="black", lw=0.5, ls=(0, (1, 1.5)))
        ax.set_xlim(-2, 52); ax.set_xticks(range(0, 51, 10)); ax.set_ylim(0, 3.2)
        ax.set_xlabel("Onboard delay (ms)")
        ax.text(0.97, 0.85, f"ISD {isd / 1e3:.0f} km", transform=ax.transAxes, fontsize=8, ha="right", va="top",
                bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="#BFBFBF", lw=0.5))
    axs[0].set_ylabel("Cab-camera bitrate\nat 99.9% (Mbit/s)")
    h, l = axs[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", bbox_to_anchor=(0.5, 0.93), ncol=4, handlelength=2.2, columnspacing=1.2)
    for ax, s_ in zip(axs, ("(a)", "(b)", "(c)")):
        ps.panel_label(ax, s_)
    ps.save(fig, OUT, "fig12_safety_bitrate_rule")


if __name__ == "__main__":
    if "--plot" not in sys.argv:
        simulate()
    plot()
