"""Figure 7 (scenario S5, claim C3). Question: where does the safety-video delay excursion come from -
the handover interruption itself or the low SINR at the cell edge - and which queue absorbs it?
All frames of 30 seeds at 350 km/h, ISD 3 km, reference load, strict priority, are aligned on the time
to the nearest cell border (where the geometric handover happens).
(a) Share of safety-video frames late (> 80 ms radio budget) or lost, per 250 ms bin, for: RMa with LOS
    probability and a 50 ms handover interruption (baseline); the same with no interruption; constant LOS.
(b) Mean backlog of the safety and saloon queues at the active TAT (baseline case).
Usage: python fig07_cell_border/run.py [--plot]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from common import params as prm, sim, plotstyle as ps, io

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs")
V = prm.v
CASES = (("base", dict(), True), ("noho", dict(t_ho_ms=0.0), False), ("los", dict(force_los=1.0), False))
T_MIN, T_MAX, BIN = -15.0, 15.0, 0.25


def tau(x, isd, v):
    """Signed time (s) from the nearest cell border; negative = before the border."""
    xb = np.round((x - isd / 2) / isd) * isd + isd / 2
    return (x - xb) / v


def simulate():
    sp, isd, b = V("speed_stress_kmh"), V("isd_base_m"), V("bitrate_ref_mbps") * 1e6
    nh = V("n_hp"); nb = V("n_cam") - nh
    edges = np.arange(T_MIN, T_MAX + BIN / 2, BIN)
    nbin = edges.size - 1
    out, rows = dict(edges=edges), []
    for key, kw, trace in CASES:
        cfgs = sim.load_cfgs(sp, isd, "SP", nh, nb, b, b, trace=trace, **kw)
        taus, dels = [], []
        bh, bb, cnt = np.zeros(nbin), np.zeros(nbin), np.zeros(nbin)
        for c in [cfgs[i:i + 8] for i in range(0, len(cfgs), 8)]:
            for r in sim.run_many(c):
                v = r["v_mps"]
                x = r["x0"] + v * r["arr_hp"] * 1e-3
                taus.append(tau(x, isd, v)); dels.append(r["delay_hp"])
                if trace:
                    t = np.arange(r["trace_buf_hp"].size) * 1e-3
                    tt = tau(r["x0"] + v * t, isd, v)
                    k = np.digitize(tt, edges) - 1; ok = (k >= 0) & (k < nbin)
                    bh += np.bincount(k[ok], r["trace_buf_hp"][ok], nbin)
                    bb += np.bincount(k[ok], r["trace_buf_be"][ok], nbin)
                    cnt += np.bincount(k[ok], None, nbin)
        T = np.concatenate(taus); Dl = np.concatenate(dels)
        k = np.digitize(T, edges) - 1
        p50, p99, late = np.full(nbin, np.nan), np.full(nbin, np.nan), np.full(nbin, np.nan)
        for j in range(nbin):
            d = Dl[k == j]
            if d.size:
                p50[j], p99[j] = sim.pct(d, 50), sim.pct(d, 99)
                late[j] = np.mean(d > prm.radio_budget_ms())
        out[key + "_p50"], out[key + "_p99"], out[key + "_late"] = p50, p99, late
        if trace:
            out["buf_hp"], out["buf_be"] = bh / np.maximum(cnt, 1), bb / np.maximum(cnt, 1)
        far = (T < -4.0) | (T > 2.0)
        rows.append([key, int(Dl.size), round(np.mean(Dl[far] <= prm.radio_budget_ms()) * 100, 3),
                     round(np.mean(Dl[~far] <= prm.radio_budget_ms()) * 100, 3),
                     round(np.mean(Dl <= prm.radio_budget_ms()) * 100, 3)])
        print(key, rows[-1], flush=True)
    io.write_csv(os.path.join(OUT, "fig07_summary.csv"), rows,
                 ["case", "safety_frames", "within_80ms_pct_away_from_border", "within_80ms_pct_border_window_-4s_to_+2s",
                  "within_80ms_pct_all"])
    mid = 0.5 * (edges[1:] + edges[:-1])
    io.write_csv(os.path.join(OUT, "fig07_binned.csv"),
                 [[round(m, 2)] + [out[c + s][j] for c, _, _ in CASES for s in ("_p50", "_p99", "_late")]
                  + [out["buf_hp"][j], out["buf_be"][j]] for j, m in enumerate(mid)],
                 ["tau_s"] + [c + s for c, _, _ in CASES for s in ("_p50_ms", "_p99_ms", "_share_late")]
                 + ["base_backlog_hp_bit", "base_backlog_be_bit"])
    np.savez(os.path.join(OUT, "fig07_data.npz"), **out)
    io.write_meta(OUT, dict(script="fig07_cell_border/run.py", seeds=list(V("seeds")), speed_kmh=sp, isd_m=isd,
                            bin_s=BIN))


def plot():
    D = np.load(os.path.join(OUT, "fig07_data.npz"))
    e = D["edges"]; mid = 0.5 * (e[1:] + e[:-1])
    ps.apply()
    fig, (ax, bx) = ps.plt.subplots(2, 1, figsize=(ps.WIDTH_FULL, ps.WIDTH_FULL * 0.52), sharex=True,
                                    gridspec_kw=dict(height_ratios=[1.3, 1], hspace=0.18))
    C = ps.OKABE
    floor = 1e-5
    sty = (("base", C["blue"], "-", 1.4, "RMa, LOS probability, 50 ms interruption"),
           ("noho", C["purple"], "--", 1.0, "RMa, LOS probability, no interruption"),
           ("los", C["vermillion"], (0, (1, 1)), 1.4, "RMa, constant LOS, 50 ms interruption"))
    for key, col, ls, lw, lab in sty:
        ax.step(mid, np.maximum(D[key + "_late"], floor), where="mid", color=col, ls=ls, lw=lw, label=lab)
    ax.axhline(1e-3, color=C["grey"], lw=0.7)
    ax.text(T_MIN + 0.3, 1.3e-3, "99.9% target", fontsize=8, color="#4D4D4D")
    ax.text(T_MIN + 0.3, 1.7e-5, "No late or lost frame", fontsize=8, color="#4D4D4D", ha="left")
    ax.set_yscale("log"); ax.set_ylim(floor * 0.8, 40.0); ax.set_yticks([1e-5, 1e-4, 1e-3, 1e-2, 1e-1, 1e0])
    ax.set_yticklabels(["0", "0.01", "0.1", "1", "10", "100"]); ax.yaxis.set_minor_formatter(ps.plt.NullFormatter())
    ax.set_ylabel("Safety frames late or lost (%)")
    ax.legend(loc="upper left", ncol=1, framealpha=0.95)
    bx.plot(mid, D["buf_be"] / 1e3, color=C["orange"], ls="-.", label="Saloon queue (BE)")
    bx.plot(mid, D["buf_hp"] / 1e3, color=C["blue"], label="Safety queue (HP)")
    bx.set_yscale("log"); bx.set_ylim(10, 4e5); bx.set_yticks([1e1, 1e2, 1e3, 1e4, 1e5])
    bx.set_ylabel("Mean TAT backlog (kbit)")
    bx.set_xlabel("Time from cell border (s); 1 s = 97 m of track at 350 km/h")
    bx.legend(loc="lower left", ncol=2, bbox_to_anchor=(0.0, 0.27))
    for a_ in (ax, bx):
        a_.axvline(0, color=C["grey"], lw=0.8)
    ax.text(0.3, 0.55, "Cell border and handover", fontsize=8, color="#4D4D4D", va="center")
    bx.set_xlim(T_MIN, T_MAX); bx.set_xticks(range(-15, 16, 5))
    ps.panel_label(ax, "(a)"); ps.panel_label(bx, "(b)")
    ps.save(fig, OUT, "fig07_cell_border")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    if "--plot" not in sys.argv:
        simulate()
    plot()
