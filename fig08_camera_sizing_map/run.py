"""Figure 8 (scenario S6, claim C4). Question: how many safety (HP) cameras can one 5 MHz carrier serve
with 99.9% of frames inside the 80 ms radio budget, as a function of ISD and per-camera bitrate, and how
much does trackside line of sight (LOS) add? The 16-camera train is kept: n HP + (16 - n) BE cameras,
strict priority, 350 km/h (stress case), 30 seeds per test.
(a) 3GPP TR 38.901 RMa with LOS probability (baseline). (b) Constant LOS (sensitivity case).
Search: for each bitrate, ISD rises and the search starts from the previous maximum (capacity falls with
ISD), stepping up while the target holds and down while it fails.
Speed check: at ISD 1/3/5 km and 1.5/3/4.5 Mbit/s the baseline maximum is re-tested at 150 and 250 km/h.
Usage: python fig08_camera_sizing_map/run.py [--plot]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from common import params as prm, sim, plotstyle as ps, io

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs")
V = prm.v
ISDS = np.array(V("isd_sweep_m"))
RATES = np.array([1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0])
ROWS = []
CACHE = {}


def meets(sp, isd, rate, n, flos):
    key = (sp, isd, rate, n, flos)
    if key in CACHE:
        return CACHE[key]
    if n == 0:
        return True
    rs = sim.run_many(sim.load_cfgs(sp, isd, "SP", n, V("n_cam") - n, rate * 1e6, rate * 1e6, force_los=flos))
    d = np.concatenate([x["delay_hp"] for x in rs])
    m = sim.hp_metrics(d)
    ok = m["rel"] >= V("target_reliability")
    ROWS.append([sp, isd / 1e3, rate, "los" if flos else "rma", n, round(m["rel"] * 100, 4),
                 round(m["p999"], 1) if np.isfinite(m["p999"]) else "inf", int(ok)])
    print(f"v={sp:.0f} ISD={isd/1e3:.1f} b={rate} {'LOS' if flos else 'RMa'} n={n}: {m['rel']*100:.3f}% ok={ok}", flush=True)
    CACHE[key] = ok
    return ok


def nmax_search(sp, isd, rate, flos, start):
    n = max(1, min(start, V("n_cam")))
    if meets(sp, isd, rate, n, flos):
        while n < V("n_cam") and meets(sp, isd, rate, n + 1, flos):
            n += 1
        return n
    while n > 0 and not meets(sp, isd, rate, n, flos):
        n -= 1
    return n


def simulate():
    sp = V("speed_stress_kmh")
    grid = {}
    for flos in (0.0, 1.0):
        G = np.zeros((RATES.size, ISDS.size), int)
        for i, b in enumerate(RATES):
            prev = int(9.0 // b)
            for j, isd in enumerate(ISDS):
                prev = nmax_search(sp, isd, b, flos, prev)
                G[i, j] = prev
        grid["los" if flos else "rma"] = G
    check = []
    for isd in (1000.0, 3000.0, 5000.0):
        for b in (1.5, 3.0, 4.5):
            n = grid["rma"][list(RATES).index(b), list(ISDS).index(isd)]
            for v in (150.0, 250.0):
                ok_n = meets(v, isd, b, n, 0.0)
                ok_n1 = meets(v, isd, b, n + 1, 0.0) if n < V("n_cam") else False
                check.append([v, isd / 1e3, b, n, int(ok_n), int(ok_n1), int(ok_n and not ok_n1)])
    io.write_csv(os.path.join(OUT, "fig08_tests.csv"), ROWS,
                 ["speed_kmh", "isd_km", "bitrate_mbps", "channel", "n_hp", "hp_within_budget_pct", "p99_9_ms", "meets_99_9"])
    io.write_csv(os.path.join(OUT, "fig08_speed_check.csv"), check,
                 ["speed_kmh", "isd_km", "bitrate_mbps", "nmax_at_350", "meets_n", "meets_n_plus_1", "same_max_as_350"])
    io.write_csv(os.path.join(OUT, "fig08_max_hp_cameras.csv"),
                 [[ch, RATES[i], ISDS[j] / 1e3, int(grid[ch][i, j])] for ch in ("rma", "los")
                  for i in range(RATES.size) for j in range(ISDS.size)],
                 ["channel", "bitrate_mbps", "isd_km", "max_hp_cameras_350kmh"])
    np.savez(os.path.join(OUT, "fig08_data.npz"), rates=RATES, isds=ISDS, rma=grid["rma"], los=grid["los"])
    io.write_meta(OUT, dict(script="fig08_camera_sizing_map/run.py", seeds=list(V("seeds")), speed_kmh=sp))


def plot():
    D = np.load(os.path.join(OUT, "fig08_data.npz"))
    rt, isd = D["rates"], D["isds"] / 1e3
    ps.apply()
    fig = ps.plt.figure(figsize=(ps.WIDTH_FULL, ps.WIDTH_FULL * 0.40))
    gs = fig.add_gridspec(1, 3, width_ratios=[1, 1, 0.05], wspace=0.10)
    axs = [fig.add_subplot(gs[0]), fig.add_subplot(gs[1])]
    cax = fig.add_subplot(gs[2])
    vmax = max(int(D["rma"].max()), int(D["los"].max()))
    cmap = ps.plt.get_cmap("cividis", vmax + 1)
    for ax, key, lab in zip(axs, ("rma", "los"), ("(a)", "(b)")):
        G = D[key]
        im = ax.imshow(G, origin="lower", cmap=cmap, vmin=-0.5, vmax=vmax + 0.5, aspect="auto",
                       extent=[isd[0] - 0.25, isd[-1] + 0.25, rt[0] - 0.25, rt[-1] + 0.25])
        for i in range(rt.size):
            for j in range(isd.size):
                val = int(G[i, j])
                ax.text(isd[j], rt[i], str(val), ha="center", va="center", fontsize=8,
                        color="black" if val > 0.55 * vmax else "white")
        M = G >= V("n_hp")  # cells that support the two cab cameras
        hx, hy = 0.25, 0.25
        for i in range(rt.size):
            for j in range(isd.size):
                if not M[i, j]:
                    continue
                for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    ii, jj = i + di, j + dj
                    if 0 <= ii < rt.size and 0 <= jj < isd.size and M[ii, jj]:
                        continue
                    x0, y0 = isd[j], rt[i]
                    if di:
                        xs = [x0 - hx, x0 + hx]; ys = [y0 + di * hy] * 2
                    else:
                        xs = [x0 + dj * hx] * 2; ys = [y0 - hy, y0 + hy]
                    ax.plot(xs, ys, color=ps.OKABE["vermillion"], lw=1.4, solid_capstyle="projecting")
        ax.plot(V("isd_base_m") / 1e3, V("bitrate_ref_mbps"), marker="s", ms=13, mfc="none",
                mec=ps.OKABE["vermillion"], mew=1.2, ls="")
        ax.set_xticks([1, 2, 3, 4, 5]); ax.set_yticks([1, 2, 3, 4, 5]); ax.grid(False)
        ps.panel_label(ax, lab)
    axs[1].set_yticklabels([])
    axs[0].set_ylabel("Bitrate per camera (Mbit/s)")
    fig.text(0.47, 0.03, "Inter-site distance (km)", ha="center", va="top", fontsize=8)
    from matplotlib.lines import Line2D
    hd = [Line2D([], [], color=ps.OKABE["vermillion"], lw=1.4),
          Line2D([], [], marker="s", ms=8, mfc="none", mec=ps.OKABE["vermillion"], mew=1.2, ls="")]
    fig.legend(hd, ["Two cab cameras supported", "Stress case (3 km, 3 Mbit/s)"], loc="lower right",
               bbox_to_anchor=(axs[1].get_position().x1, axs[1].get_position().y1 + 0.075), ncol=2,
               handlelength=1.6, columnspacing=1.2, borderaxespad=0)
    cb = fig.colorbar(im, cax=cax, ticks=range(0, vmax + 1))
    cb.set_label("Safety cameras at 99.9% within 80 ms")
    ps.save(fig, OUT, "fig08_camera_sizing_map")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    if "--plot" not in sys.argv:
        simulate()
    plot()
