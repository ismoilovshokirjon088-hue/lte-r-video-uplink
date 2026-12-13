"""Figure 6 (scenario S3, claims C2 and C3). Question: how do train speed and camera load jointly set
safety-video reliability under each scheduler, and what does strict priority cost the saloon video?
Grid: speed 150-350 km/h (25 km/h steps) x per-camera bitrate 0.25-5 Mbit/s, ISD 3 km, 16 cameras
(2 cab cameras HP + 14 saloon cameras BE), 30 seeds per cell, 3GPP TR 38.901 RMa with LOS probability.
(a) Strict priority (SP): share of safety-video frames within the radio budget.
(b) SP: saloon-video (BE) throughput delivered to the ground (any delay; the NVR keeps every frame).
(c) Safety-video share pooled over the nine speeds for SP and FCFS, with the range over speeds; the
    99.9% and 99% boundaries are interpolated on the pooled curve (speed homogeneity tested by chi-square).
Usage: python fig06_reliability_map/run.py [--plot]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from common import params as prm, sim, plotstyle as ps, io

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs")
V = prm.v
NINES_CAP = 5.0


def nines(r):
    return -np.log10(np.maximum(1.0 - np.asarray(r, float), 10 ** -NINES_CAP))


def simulate():
    speeds, rates = np.array(V("speeds_sweep_kmh")), np.array(V("bitrate_sweep_mbps"))
    isd, nh = V("isd_base_m"), V("n_hp")
    nb = V("n_cam") - nh
    res = {k: np.zeros((rates.size, speeds.size)) for k in
           ("rel_sp", "rel_fcfs", "ci_sp", "ci_fcfs", "be_sp", "be_fcfs", "p95_sp", "p95_fcfs")}
    rows = []
    for j, sp in enumerate(speeds):
        for i, b in enumerate(rates):
            for sch in ("SP", "FCFS"):
                rs = sim.run_many(sim.load_cfgs(sp, isd, sch, nh, nb, b * 1e6, b * 1e6))
                d = np.concatenate([r["delay_hp"] for r in rs])
                m = sim.hp_metrics(d)
                per = sim.ci95([sim.hp_metrics(r["delay_hp"])["rel"] for r in rs])
                dbe = np.concatenate([r["delay_be"] for r in rs])
                be_ok = float(np.mean([r["thr_be_bps"] for r in rs])) / 1e6  # saloon Mbit/s delivered (any delay)
                be_300 = float(np.mean(dbe <= V("disc_be_ms"))) * nb * b
                k = sch.lower()
                res["rel_" + k][i, j], res["ci_" + k][i, j] = m["rel"], per[1]
                res["be_" + k][i, j], res["p95_" + k][i, j] = be_ok, min(m["p95"], 1e4)
                rows.append([sp, b, 16 * b, sch, round(m["rel"] * 100, 4), round(per[1] * 100, 4),
                             round(min(m["p95"], 1e4), 1), round(be_ok, 3), round(be_300, 3)])
                print(f"v={sp:.0f} b={b} {sch}: HP {m['rel']*100:.3f}%  BE {be_ok:.2f} Mbit/s", flush=True)
    io.write_csv(os.path.join(OUT, "fig06_reliability_map.csv"), rows,
                 ["speed_kmh", "bitrate_per_camera_mbps", "offered_total_mbps", "scheduler",
                  "hp_within_budget_pct_pooled", "ci95_half_pct", "hp_p95_ms_pooled_cap1e4",
                  "be_delivered_mbps", "be_delivered_within_300ms_mbps"])
    np.savez(os.path.join(OUT, "fig06_data.npz"), speeds=speeds, rates=rates, **res)
    io.write_meta(OUT, dict(script="fig06_reliability_map/run.py", seeds=list(V("seeds")), isd_m=isd,
                            radio_budget_ms=prm.radio_budget_ms()))


def edges(c, log=False):
    c = np.asarray(c, float)
    if log:
        lc = np.log(c); m = np.exp(0.5 * (lc[1:] + lc[:-1]))
        return np.r_[c[0] ** 2 / m[0], m, c[-1] ** 2 / m[-1]]
    m = 0.5 * (c[1:] + c[:-1])
    return np.r_[2 * c[0] - m[0], m, 2 * c[-1] - m[-1]]


def pooled(D, key):
    """Speed-pooled share per bitrate (mean over the nine speeds, equal seeds per speed), its 95% CI
    half-width, the min/max over speeds and the chi-square p-value of speed homogeneity."""
    from scipy import stats
    t = stats.t.ppf(0.975, len(V("seeds")) - 1)
    x, ci = D["rel_" + key], D["ci_" + key]
    se = ci / t
    m = x.mean(axis=1)
    half = t * np.sqrt((se ** 2).sum(axis=1)) / x.shape[1]
    p = np.ones(x.shape[0])
    for i in range(x.shape[0]):
        if np.all(se[i] > 0):
            w = 1 / se[i] ** 2; mw = (w * x[i]).sum() / w.sum()
            p[i] = stats.chi2.sf(((x[i] - mw) ** 2 * w).sum(), x.shape[1] - 1)
    return m, half, x.min(axis=1), x.max(axis=1), p


def crossing(rt, r, level):
    """Bitrate where the pooled share falls through `level`, interpolated in nines over log bitrate."""
    n, L = nines(r), nines(level)
    for i in range(len(rt) - 1):
        if n[i] >= L > n[i + 1]:
            f = (n[i] - L) / (n[i] - n[i + 1])
            return float(np.exp(np.log(rt[i]) + f * (np.log(rt[i + 1]) - np.log(rt[i]))))
    return float("nan")


def plot():
    D = np.load(os.path.join(OUT, "fig06_data.npz"))
    sp, rt = D["speeds"], D["rates"]
    m_sp, h_sp, lo_sp, hi_sp, p_sp = pooled(D, "sp")
    m_fc, h_fc, lo_fc, hi_fc, _ = pooled(D, "fcfs")
    cr = {lev: (crossing(rt, m_sp, lev), crossing(rt, m_sp + h_sp, lev), crossing(rt, m_sp - h_sp, lev))
          for lev in (0.999, 0.99)}
    rows = [[b, round(100 * a, 4), round(100 * h, 4), round(100 * l, 4), round(100 * u, 4), round(pp, 3),
             round(100 * f, 4)] for b, a, h, l, u, pp, f in zip(rt, m_sp, h_sp, lo_sp, hi_sp, p_sp, m_fc)]
    io.write_csv(os.path.join(OUT, "fig06_pooled_over_speed.csv"), rows,
                 ["bitrate_per_camera_mbps", "sp_pooled_pct", "sp_ci95_half_pct", "sp_min_over_speeds_pct",
                  "sp_max_over_speeds_pct", "sp_speed_homogeneity_p", "fcfs_pooled_pct"])
    io.write_csv(os.path.join(OUT, "fig06_boundaries.csv"),
                 [[f"{100*k:g}", round(v[0], 3), round(min(v[1:]), 3), round(max(v[1:]), 3)] for k, v in cr.items()],
                 ["target_pct", "bitrate_mbps_pooled", "bitrate_ci_low", "bitrate_ci_high"])
    for k, v in cr.items():
        print(f"SP pooled boundary {100*k:g}%: {v[0]:.3f} Mbit/s (CI {min(v[1:]):.3f}-{max(v[1:]):.3f}); "
              f"min homogeneity p = {p_sp[np.isfinite(p_sp)].min():.3f}")
    ps.apply()
    C = ps.OKABE
    fig = ps.plt.figure(figsize=(ps.WIDTH_FULL, ps.WIDTH_FULL * 0.43))
    y0, hh = 0.14, 0.62
    axa = fig.add_axes([0.075, y0, 0.26, hh]); axb = fig.add_axes([0.39, y0, 0.26, hh], sharey=axa)
    axc = fig.add_axes([0.735, y0, 0.25, hh], sharey=axa)
    cba = fig.add_axes([0.075, 0.835, 0.26, 0.03]); cbb = fig.add_axes([0.39, 0.835, 0.26, 0.03])
    X, Y = edges(sp), edges(rt, log=True)
    ref = (V("speed_stress_kmh"), V("bitrate_ref_mbps"))
    im = axa.pcolormesh(X, Y, nines(D["rel_sp"]), cmap="viridis", vmin=0, vmax=NINES_CAP, shading="flat")
    im2 = axb.pcolormesh(X, Y, D["be_sp"], cmap="magma", vmin=0, shading="flat")  # no grey mid-tone
    for cax, imx, lab, ticks, tl in ((cba, im, "Safety frames within 80 ms under SP (%)", [0, 1, 2, 3, 4, 5],
                                      ["0", "90", "99", "99.9", "99.99", "≥99.999"]),
                                     (cbb, im2, "Saloon video delivered under SP (Mbit/s)", [0, 2, 4, 6], None)):
        cb = fig.colorbar(imx, cax=cax, orientation="horizontal", ticks=ticks)
        if tl: cb.ax.set_xticklabels(tl)
        cb.ax.xaxis.set_ticks_position("top"); cb.ax.xaxis.set_label_position("top"); cb.set_label(lab)
    for lev, ls, lw in ((0.999, "-", 1.1), (0.99, "--", 0.9)):
        b = cr[lev][0]
        for ax in (axa, axc):
            ax.axhline(b, color="white" if ax is axa else "black", lw=lw, ls=ls)
        axa.text(X[0] + 4, b * 1.05, f"{100*lev:g}%", color="white", fontsize=8, va="bottom")
    for ax in (axa, axb):
        ax.set_xticks([150, 200, 250, 300, 350]); ax.grid(False)
        ax.axvline(V("speed_fleet_kmh"), color="white" if ax is axa else "#8C8C8C", lw=0.6 if ax is axa else 0.9, ls=":")
        ax.plot(*ref, marker="*", ms=8, mfc="white", mec="black", mew=0.5, ls="")
    ax = axc
    for m, lo, hi, col, mk, lab in ((m_sp, lo_sp, hi_sp, C["blue"], "o", "SP"),
                                     (m_fc, lo_fc, hi_fc, C["vermillion"], "s", "FCFS")):
        ax.fill_betweenx(rt, nines(lo), nines(hi), color=col, alpha=0.25, lw=0)
        ax.plot(nines(m), rt, color=col, marker=mk, ms=3.5, lw=1.1, label=lab)
    ax.fill_betweenx([], [], [], color="grey", alpha=0.35, lw=0, label="Range over speeds")
    for L in (2, 3):
        ax.axvline(L, color=C["grey"], lw=0.6, ls=(0, (3, 3)))
    for lev in (0.999, 0.99):
        b = cr[lev][0]
        ax.text(0.3, b * 1.04, f"{b:.2f} Mbit/s", fontsize=8, ha="left", va="bottom")
    ax.set_xlim(-0.3, 4.3); ax.set_xticks([0, 1, 2, 3, 4])  # 0% (FCFS) sits inside the axes
    ax.axvline(0, color=C["grey"], lw=0.6)
    ax.set_xticklabels(["0", "90", "99", "99.9", "99.99"])
    ax.set_xlabel("Speed-pooled share within 80 ms (%)")
    ax.grid(axis="y", visible=False)
    ax.legend(loc="lower right", bbox_to_anchor=(1.0, 1.02), ncol=3, handlelength=1.4, columnspacing=1.0,
              borderaxespad=0)
    axa.set_yscale("log"); axa.set_ylim(Y[0], Y[-1])
    axa.set_yticks([0.25, 0.5, 1, 2, 3, 5]); axa.set_yticklabels(["0.25", "0.5", "1", "2", "3", "5"])
    axa.yaxis.set_minor_formatter(ps.plt.NullFormatter())
    for a in (axb,):
        a.tick_params(labelleft=False)
    axc.tick_params(labelleft=True)
    axa.set_ylabel("Bitrate per camera (Mbit/s)")
    fig.text(0.3625, 0.035, "Train speed (km/h)", ha="center", va="center")
    for a, s, x in ((axa, "(a)", 0.075), (axb, "(b)", 0.39), (axc, "(c)", 0.735)):
        fig.text(x - 0.005, 0.965, s, ha="right", va="center", fontsize=8, fontweight="bold")
    ps.save(fig, OUT, "fig06_reliability_map")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    if "--plot" not in sys.argv:
        simulate()
    plot()
