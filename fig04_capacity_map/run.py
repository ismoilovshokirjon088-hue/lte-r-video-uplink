"""Figure 4 (scenario S1, claim C1). Question: what limits the uplink capacity that one 5 MHz
LTE-R carrier gives the train - speed or inter-site distance (ISD) - and where in the cell is it lost?
(a) Mean full-buffer uplink capacity over speed 150-350 km/h x ISD 1-5 km (3GPP TR 38.901 RMa with
    LOS probability, 30 seeds per cell).
(b) Delivered throughput versus distance from the serving base station at 350 km/h, ISD 3 km:
    RMa with LOS probability versus constant LOS (trackside-optimised coverage, sensitivity case).
Usage: python fig04_capacity_map/run.py            (simulate and plot)
       python fig04_capacity_map/run.py --plot     (plot from outputs/fig04_data.npz)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from common import params as prm, sim, plotstyle as ps, io

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs")
V = prm.v
BIN_M = 50.0


def simulate():
    speeds, isds = np.array(V("speeds_sweep_kmh")), np.array(V("isd_sweep_m"))
    cap = np.zeros((isds.size, speeds.size)); ci = np.zeros_like(cap)
    rows = []
    for i, isd in enumerate(isds):
        for j, sp in enumerate(speeds):
            c = sim.capacity(sp, isd) / 1e6
            m, h = sim.ci95(c)
            cap[i, j], ci[i, j] = m, h
            rows.append([sp, isd / 1e3, round(m, 3), round(h, 3), round(c.min(), 3), round(c.max(), 3)])
            print(f"v={sp:.0f} ISD={isd/1e3:.1f} km: {m:.3f} +/- {h:.3f} Mbit/s", flush=True)
    io.write_csv(os.path.join(OUT, "fig04a_capacity_map.csv"), rows,
                 ["speed_kmh", "isd_km", "capacity_mean_mbps", "ci95_half_mbps", "seed_min_mbps", "seed_max_mbps"])
    # (b) throughput versus distance from the serving BS
    sp, isd = V("speed_stress_kmh"), V("isd_base_m")
    edges = np.arange(0.0, isd / 2 + BIN_M, BIN_M)
    prof = {}
    for name, flos in (("rma", 0.0), ("los", 1.0)):
        rs = sim.run_many([dict(speed=sp, isd=isd, seed=s, fullbuf=True, trace=True, force_los=flos)
                           for s in sim.seeds()])
        per_seed = []
        for r in rs:
            t = np.arange(r["trace_del"].size) * 1e-3
            x = r["x0"] + r["v_mps"] * t
            d = np.abs(x - np.round(x / isd) * isd)
            bits, _ = np.histogram(d, edges, weights=r["trace_del"])
            tt, _ = np.histogram(d, edges)
            with np.errstate(invalid="ignore", divide="ignore"):
                per_seed.append(bits / (tt * 1e-3) / 1e6)
        prof[name] = np.array(per_seed)
        print(name, "mean", np.nanmean(prof[name]), flush=True)
    np.savez(os.path.join(OUT, "fig04_data.npz"), speeds=speeds, isds=isds, cap=cap, ci=ci,
             edges=edges, rma=prof["rma"], los=prof["los"])
    mid = 0.5 * (edges[1:] + edges[:-1])
    io.write_csv(os.path.join(OUT, "fig04b_throughput_vs_distance.csv"),
                 [[m, round(np.nanmean(prof["rma"][:, k]), 3), round(np.nanpercentile(prof["rma"][:, k], 10), 3),
                   round(np.nanmean(prof["los"][:, k]), 3), round(np.nanpercentile(prof["los"][:, k], 10), 3)]
                  for k, m in enumerate(mid)],
                 ["distance_m", "rma_mean_mbps", "rma_p10_mbps", "los_mean_mbps", "los_p10_mbps"])
    io.write_meta(OUT, dict(script="fig04_capacity_map/run.py", seeds=list(V("seeds")),
                            speed_kmh_b=sp, isd_m_b=isd, bin_m=BIN_M))


def plot():
    D = np.load(os.path.join(OUT, "fig04_data.npz"))
    speeds, isds, cap = D["speeds"], D["isds"] / 1e3, D["cap"]
    ps.apply()
    fig, (ax, bx) = ps.plt.subplots(1, 2, figsize=(ps.WIDTH_FULL, ps.WIDTH_FULL * 0.36),
                                    gridspec_kw=dict(width_ratios=[1.1, 1], wspace=0.42))
    ds, di = 12.5, 0.25
    im = ax.pcolormesh(np.r_[speeds - ds, speeds[-1] + ds], np.r_[isds - di, isds[-1] + di], cap,
                       cmap="cividis", shading="flat", vmin=np.floor(cap.min() * 5) / 5, vmax=9.0)
    cs = ax.contour(speeds, isds, cap, levels=[8.2, 8.6, 8.9], colors="white", linewidths=0.7)
    ax.clabel(cs, fmt="%.1f", fontsize=8, inline_spacing=2, manual=[(190, 4.25), (190, 3.35), (190, 2.17)])
    ax.axvline(V("speed_fleet_kmh"), color="white", lw=0.8, ls="--")
    ax.text(V("speed_fleet_kmh") - 4, 4.93, "Fleet maximum", color="white", ha="right", va="top", fontsize=8)
    ax.plot(V("speed_stress_kmh"), V("isd_base_m") / 1e3, marker="*", ms=9, mfc="white", mec="black", mew=0.6, ls="")
    ax.annotate("Stress case", (V("speed_stress_kmh"), V("isd_base_m") / 1e3), xytext=(300, 2.35),
                color="white", fontsize=8, ha="center",
                arrowprops=dict(arrowstyle="-", color="white", lw=0.6))
    ax.set_xticks([150, 200, 250, 300, 350]); ax.set_yticks([1, 2, 3, 4, 5])
    ax.set_xlabel("Train speed (km/h)"); ax.set_ylabel("Inter-site distance (km)")
    ax.grid(False)
    cb = fig.colorbar(im, ax=ax, pad=0.02)
    cb.set_label("Mean uplink capacity (Mbit/s)")
    # (b)
    e = D["edges"]; mid = 0.5 * (e[1:] + e[:-1])
    sty = (("rma", ps.OKABE["blue"], "-", "RMa, LOS probability"),
           ("los", ps.OKABE["vermillion"], "--", "RMa, constant LOS"))
    for key, col, ls, lab in sty:
        y = D[key]
        bx.plot(mid, np.nanmean(y, 0), color=col, ls=ls, label=lab)
        bx.fill_between(mid, np.nanpercentile(y, 10, 0), np.nanpercentile(y, 90, 0), color=col, alpha=0.18, lw=0)
    bx.set_xlim(0, e[-1]); bx.set_ylim(6.0, 9.4)
    bx.set_xlabel("Distance from serving base station (m)")
    bx.set_ylabel("Delivered throughput (Mbit/s)")
    bx.text(e[-1] - 20, 6.12, "Cell border", ha="right", fontsize=8, color="#4D4D4D")
    bx.legend(loc="lower left", title="Mean, 10th–90th percentile of seeds", title_fontsize=8, alignment="left")
    ps.panel_label(ax, "(a)"); ps.panel_label(bx, "(b)")
    ps.save(fig, OUT, "fig04_capacity_map")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    if "--plot" not in sys.argv:
        simulate()
    plot()
