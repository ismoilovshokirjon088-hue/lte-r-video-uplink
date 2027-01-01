"""Scenario S7: check the queueing part of the simulator against M/G/1 priority theory.
Channel, HARQ errors, handover, grant delay and decoding delay are switched off; capacity is fixed
at C = 9 Mbit/s; each camera sends Poisson frame arrivals (3 frames/s) of fixed size, so service is
deterministic. The scheduler fills each 1 ms TTI from the HP queue first, which makes it a
preemptive-resume priority queue at TTI granularity. Theory (mean sojourn time):
  HP: T1 = S + lambda1*S^2 / (2(1-rho1))
  BE: T2 = S/(1-rho1) + lambda*S^2 / (2(1-rho1)(1-rho))
  FCFS: T = S + lambda*S^2 / (2(1-rho))   (Pollaczek-Khinchine)
Usage: python table5_validation/run.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from common import params as prm, sim, io

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs")
V = prm.v
C_BPS = 9e6
FPS = 3.0
N_HP, N_BE = 2, 6


def main():
    rows = []
    for rho in (0.2, 0.35, 0.5):
        rate = rho * C_BPS / (N_HP + N_BE)
        S = (rate / FPS) / C_BPS * 1e3  # ms
        l1, l = N_HP * FPS / 1e3, (N_HP + N_BE) * FPS / 1e3  # per ms
        r1 = l1 * S
        th = dict(SP_HP=S + l1 * S ** 2 / (2 * (1 - r1)),
                  SP_BE=S / (1 - r1) + l * S ** 2 / (2 * (1 - r1) * (1 - rho)),
                  FCFS=S + l * S ** 2 / (2 * (1 - rho)))
        for sch in ("SP", "FCFS"):
            cfgs = [dict(speed=150.0, isd=3000.0, seed=s, scheduler=sch, n_hp=N_HP, n_be=N_BE, rate_hp=rate,
                         rate_be=rate, fixed_cap_bits=int(C_BPS / 1e3), poisson=True, fps=FPS, harq=0, ho=0,
                         sched_delay_ms=0, dec_delay_ms=0, t_sim_s=600.0) for s in sim.seeds()]
            rs = sim.run_many(cfgs)
            hp = sim.ci95([np.mean(x["delay_hp"]) for x in rs])
            be = sim.ci95([np.mean(x["delay_be"]) for x in rs])
            al = sim.ci95([np.mean(np.concatenate([x["delay_hp"], x["delay_be"]])) for x in rs])
            items = [("SP_HP", hp), ("SP_BE", be)] if sch == "SP" else [("FCFS", al)]
            for name, (m, h) in items:
                err = (m - th[name]) / th[name] * 100
                rows.append([rho, round(S, 2), name, round(th[name], 2), round(m, 2), round(h, 2), round(m - th[name], 2), round(err, 2)])
                print(f"rho={rho} S={S:.1f} ms {name}: theory {th[name]:.2f}  sim {m:.2f} +/- {h:.2f}  ({err:+.2f}%)")
    # Operating point of the paper: HP load rho1 = 6/8.71 = 0.69 while the total load is far above
    # capacity (BE backlogged, discard timers active). Under preemptive priority T1 depends on rho1 only.
    for r1 in (0.69,):
        fps_o = 30.0  # short frames so that the 100 ms HP discard timer rarely truncates the sojourn time
        rate_hp = r1 * C_BPS / N_HP
        S = (rate_hp / fps_o) / C_BPS * 1e3
        l1 = N_HP * fps_o / 1e3
        th1 = S + l1 * S ** 2 / (2 * (1 - l1 * S))
        rate_be = 5.5 * C_BPS / N_BE
        cfgs = [dict(speed=150.0, isd=3000.0, seed=s, scheduler="SP", n_hp=N_HP, n_be=N_BE, rate_hp=rate_hp,
                     rate_be=rate_be, fixed_cap_bits=int(C_BPS / 1e3), poisson=True, fps=fps_o, harq=0, ho=0,
                     sched_delay_ms=0, dec_delay_ms=0, t_sim_s=300.0) for s in sim.seeds()]
        rs = sim.run_many(cfgs)
        m, h = sim.ci95([np.mean(x["delay_hp"][np.isfinite(x["delay_hp"])]) for x in rs])
        lost = np.mean([np.mean(~np.isfinite(x["delay_hp"])) for x in rs])
        err = (m - th1) / th1 * 100
        rows.append(["5.5 (HP 0.69)", round(S, 2), "SP_HP", round(th1, 2), round(m, 2), round(h, 2), round(m - th1, 2), round(err, 2)])
        print(f"overload: HP rho1={r1} S={S:.1f} ms theory {th1:.2f} sim {m:.2f} +/- {h:.2f} ({err:+.2f}%), HP lost {lost*100:.3f}%")
    io.write_csv(os.path.join(OUT, "validation.csv"), rows,
                 ["rho", "service_ms", "queue", "theory_mean_ms", "sim_mean_ms", "ci95_ms", "difference_ms", "difference_pct"])
    io.write_meta(OUT, dict(script="table5_validation/run.py", capacity_bps=C_BPS, fps=FPS,
                            note="Simulated delays include the 1 ms TTI granularity: about +0.5 ms to the next TTI boundary at arrival and up to +1 ms at completion (end of TTI). The difference column should stay within one TTI."))


if __name__ == "__main__":
    main()
