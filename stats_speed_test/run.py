"""Seed-level test of speed homogeneity for Figure 6 (replaces the frame-level chi-square test).
Frames within one seed share the same cell borders and shadowing, so they are not independent; the
unit of replication is the seed. For each bitrate, the 30 per-seed safety shares (SP, ISD 3 km) at
each of the nine speeds are compared with the Kruskal-Wallis test and one-way ANOVA.
Usage: python stats_speed_test/run.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from scipy import stats as sst
from common import params as prm, sim, io

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs")
V = prm.v


def main():
    os.makedirs(OUT, exist_ok=True)
    speeds, rates = np.array(V("speeds_sweep_kmh")), np.array(V("bitrate_sweep_mbps"))
    isd, nh = V("isd_base_m"), V("n_hp"); nb = V("n_cam") - nh
    per = np.zeros((rates.size, speeds.size, len(sim.seeds())))
    rows = []
    for i, b in enumerate(rates):
        for j, sp in enumerate(speeds):
            rs = sim.run_many(sim.load_cfgs(sp, isd, "SP", nh, nb, b * 1e6, b * 1e6))
            per[i, j] = [np.mean(x["delay_hp"] <= prm.radio_budget_ms()) for x in rs]
        g = [per[i, j] for j in range(speeds.size)]
        if np.ptp(per[i]) == 0:
            kw_p = an_p = 1.0
        else:
            kw_p = float(sst.kruskal(*g).pvalue); an_p = float(sst.f_oneway(*g).pvalue)
        rows.append([b, round(kw_p, 4), round(an_p, 4), round(per[i].mean() * 100, 4)])
        print(rows[-1], flush=True)
    io.write_csv(os.path.join(OUT, "speed_homogeneity.csv"), rows,
                 ["bitrate_per_camera_mbps", "kruskal_wallis_p", "anova_p", "mean_of_seed_shares_pct"])
    np.savez_compressed(os.path.join(OUT, "per_seed_shares.npz"), per=per, speeds=speeds, rates=rates)


if __name__ == "__main__":
    main()
