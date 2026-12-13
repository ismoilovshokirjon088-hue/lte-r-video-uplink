"""Figure 9 (scenario S7, reviewer checks). Question: which modelling assumption could change the
stress-case verdict (350 km/h, ISD 3 km, 16 x 3 Mbit/s, SP, RMa with LOS probability)?
Each factor is moved to a lower and a higher setting with every other parameter at its baseline;
model alternatives (constant LOS, 10 MHz carrier, Poisson frame arrivals) are single bars.
(a) Safety frames within the radio budget, on a 'nines' axis (-log10 of the miss share).
(b) Saloon video delivered (Mbit/s, any delay).
T_net changes only the radio budget (100 ms - T_net), so it is evaluated on the baseline delays.
Usage: python fig09_assumption_sensitivity/run.py [--plot]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from common import params as prm, sim, plotstyle as ps, io

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs")
V = prm.v
SF = ("sf_los1_db", "sf_los2_db", "sf_nlos_db")


def sf_shift(d):
    return {k: V(k) + d for k in SF}


# (factor label, [(setting label, cfg kwargs, params override)], kind)
FACTORS = (
    ("Handover interruption, 0 or 20 ms (50 ms)", [("low", dict(t_ho_ms=0.0), {}), ("high", dict(t_ho_ms=20.0), {})]),
    ("CSI age, 2 or 8 ms (4 ms)", [("low", {}, dict(la_delay_ms=2)), ("high", {}, dict(la_delay_ms=8))]),
    ("HARQ transmissions, 2 or 6 (4)", [("low", {}, dict(harq_max_tx=2)), ("high", {}, dict(harq_max_tx=6))]),
    ("BLER target, 1% or 20% (10%)", [("low", {}, dict(bler_target=0.01)), ("high", {}, dict(bler_target=0.20))]),
    ("Shadow-fading spread, −2 or +2 dB", [("low", {}, sf_shift(-2.0)), ("high", {}, sf_shift(2.0))]),
    ("Link budget, −3 or +3 dB", [("low", {}, dict(g_bs_dbi=V("g_bs_dbi") - 3)), ("high", {}, dict(g_bs_dbi=V("g_bs_dbi") + 3))]),
    ("Grant delay, 0 or 8 ms (4 ms)", [("low", dict(sched_delay_ms=0), {}), ("high", dict(sched_delay_ms=8), {})]),
    ("Core-network share, 10 or 30 ms (20 ms)", [("low", "tnet", 10.0), ("high", "tnet", 30.0)]),
    ("Constant LOS", [("alt", dict(force_los=1.0), {})]),
    ("10 MHz carrier", [("alt", {}, dict(bw_hz=50 * 180e3))]),
    ("Poisson frame arrivals", [("alt", dict(poisson=True), {})]),
)


def run_case(kw, ovr):
    sp, isd, b = V("speed_stress_kmh"), V("isd_base_m"), V("bitrate_ref_mbps") * 1e6
    nh = V("n_hp"); nb = V("n_cam") - nh
    rs = sim.run_many(sim.load_cfgs(sp, isd, "SP", nh, nb, b, b, ovr=ovr, **kw))
    return np.concatenate([r["delay_hp"] for r in rs]), [r["delay_hp"] for r in rs], \
        np.array([r["thr_be_bps"] for r in rs]) / 1e6


def summarize(dh, per, be, budget):
    rel = float(np.mean(dh <= budget))
    ci = sim.ci95([float(np.mean(d <= budget)) for d in per])[1]
    return rel, ci, float(be.mean()), sim.ci95(be)[1], float(np.mean(~np.isfinite(dh)))


def simulate():
    bud = prm.radio_budget_ms()
    dh0, per0, be0 = run_case({}, {})
    rows = [["Baseline", "base", *np.round(summarize(dh0, per0, be0, bud), 6)]]
    print(rows[-1], flush=True)
    for lab, sets in FACTORS:
        for sname, kw, ovr in sets:
            if kw == "tnet":
                b2 = V("target_delay_ms") - ovr - V("t_fixed_ms")
                r = summarize(dh0, per0, be0, b2)
            else:
                r = summarize(*run_case(kw, ovr), bud)
            rows.append([lab, sname, *np.round(r, 6)]); print(rows[-1], flush=True)
    io.write_csv(os.path.join(OUT, "fig09_sensitivity.csv"), rows,
                 ["factor", "setting", "safety_within_budget", "ci95_half", "saloon_delivered_mbps",
                  "saloon_ci95_half_mbps", "safety_not_delivered"])
    io.write_meta(OUT, dict(script="fig09_assumption_sensitivity/run.py", seeds=list(V("seeds")),
                            speed_kmh=V("speed_stress_kmh"), isd_m=V("isd_base_m"),
                            bitrate_mbps=V("bitrate_ref_mbps"), scheduler="SP", radio_budget_ms=bud))


def nines(r):
    return np.minimum(-np.log10(np.maximum(1.0 - np.asarray(r, float), 1e-12)), 5.0)


def plot():
    import csv
    with open(os.path.join(OUT, "fig09_sensitivity.csv")) as f:
        R = list(csv.DictReader(f))
    base = R[0]; R = R[1:]
    order = []
    for lab, _ in FACTORS:
        rr = [r for r in R if r["factor"] == lab]
        span = max(abs(nines(float(r["safety_within_budget"])) - nines(float(base["safety_within_budget"]))) for r in rr)
        order.append((span, lab, rr))
    order.sort(key=lambda t: t[0])
    ps.apply()
    fig, (ax, bx) = ps.plt.subplots(1, 2, figsize=(ps.WIDTH_FULL, ps.WIDTH_FULL * 0.42), sharey=True,
                                    gridspec_kw=dict(width_ratios=[1.35, 1], wspace=0.06))
    C = ps.OKABE
    col = dict(low=C["blue"], high=C["orange"], alt=C["purple"])
    hat = dict(low="", high="", alt="////")
    names = dict(low="Lower setting", high="Higher setting", alt="Alternative model")
    y = np.arange(len(order))
    b_n = float(nines(float(base["safety_within_budget"]))); b_be = float(base["saloon_delivered_mbps"])
    seen = set()
    for yi, (_, lab, rr) in zip(y, order):
        k = len(rr)
        for j, r in enumerate(rr):
            off = 0.0 if k == 1 else (-0.18 if j == 0 else 0.18)
            h = 0.62 if k == 1 else 0.34
            s = r["setting"]; lg = names[s] if s not in seen else None; seen.add(s)
            n = float(nines(float(r["safety_within_budget"])))
            ax.barh(yi + off, n - b_n, left=b_n, height=h, color=col[s], hatch=hat[s], edgecolor="white", lw=0.4, label=lg)
            bx.barh(yi + off, float(r["saloon_delivered_mbps"]) - b_be, left=b_be, height=h, color=col[s],
                    hatch=hat[s], edgecolor="white", lw=0.4)
    ax.axvline(b_n, color="black", lw=0.8); bx.axvline(b_be, color="black", lw=0.8)
    tgt = 3.0
    ax.axvline(tgt, color=C["grey"], lw=0.7, ls=(0, (4, 3)))
    ax.text(tgt + 0.05, len(order) - 0.35, "99.9% target", fontsize=8, color="#4D4D4D", va="center")
    ax.text(b_n + 0.05, len(order) - 0.35, "Baseline", fontsize=8, ha="left", va="center")
    ticks = np.array([0.92, 0.97, 0.99, 0.999, 0.9999, 0.99999])
    ax.set_xticks(nines(ticks)); ax.set_xticklabels(["92", "97", "99", "99.9", "99.99", "≥99.999"])
    ax.set_xlim(nines(0.90), 5.15)
    ax.set_xlabel("Safety frames within the radio budget (%)")
    ax.set_yticks(y); ax.set_yticklabels([o[1] for o in order])
    ax.set_ylim(-0.6, len(order) - 0.05)
    ax.grid(axis="y", visible=False); bx.grid(axis="y", visible=False)
    bx.set_xscale("log"); bx.set_xlim(2.2, 13)
    bx.set_xticks([2.5, 3, 4, 6, 8, 11]); bx.set_xticklabels(["2.5", "3", "4", "6", "8", "11"])
    bx.minorticks_off()
    bx.set_xlabel("Saloon video delivered (Mbit/s)")
    bx.text(b_be * 1.02, len(order) - 0.35, "Baseline", fontsize=8, va="center")
    h_, l_ = ax.get_legend_handles_labels()
    fig.legend(h_, l_, loc="lower center", bbox_to_anchor=(0.6, 0.885), ncol=3, handlelength=1.4, columnspacing=1.2)
    fig.subplots_adjust(top=0.85, left=0.285, right=0.985)
    ps.panel_label(ax, "(a)"); ps.panel_label(bx, "(b)")
    ps.save(fig, OUT, "fig09_assumption_sensitivity")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    if "--plot" not in sys.argv:
        simulate()
    plot()
