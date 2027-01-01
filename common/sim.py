"""Traffic generation, parameter packing, per-seed runs and statistics."""
import math
import os
from multiprocessing import Pool

import numpy as np
from scipy import stats as sst

from . import params as prm
from .engine import simulate

V = prm.v


def pack(speed_kmh, force_los=0.0, t_ho_ms=None):
    fd = prm.doppler_hz(speed_kmh)
    rp = np.array([
        V("fc_ghz"), V("p_tx_dbm"), V("g_bs_dbi"), V("g_ue_dbi"), prm.noise_dbm(),
        V("h_bs_m"), V("h_ut_m"), V("d_track_m"), V("h_bld_m"), V("w_street_m"),
        V("k_los_db"), V("sf_los1_db"), V("sf_los2_db"), V("sf_nlos_db"),
        V("dcorr_los_m"), V("dcorr_sf_los_m"), V("dcorr_sf_nlos_m"),
        fd, prm.ici_sir_lin(speed_kmh), V("bw_hz"), V("alpha"), V("sinr_min_db"), V("se_max"),
        V("bler_target"), V("olla_step_db"), V("olla_min_db"), V("olla_max_db"),
        V("t_ho_ms") if t_ho_ms is None else t_ho_ms, force_los,
    ], dtype=np.float64)
    return rp


def ipack(fixed=0, harq=1, ho=1, fullbuf=0, dec_delay=None):
    dd = V("dec_delay_ms") if dec_delay is None else dec_delay
    return np.array([V("la_delay_ms"), V("harq_rtt_ms"), V("harq_max_tx"), dd,
                     V("n_sinusoids"), fixed, harq, ho, fullbuf], dtype=np.int64)


def gop_sizes(n_frames, mean_bits, gop_n, ip_ratio, phase):
    """Frame sizes of one IPPP camera stream: one I frame every gop_n frames, ip_ratio times the
    P-frame size, mean bitrate preserved. phase = index of the first I frame within the GOP."""
    if gop_n <= 1 or ip_ratio == 1.0:
        return np.full(n_frames, int(round(mean_bits)), np.int64)
    p_bits = mean_bits * gop_n / (ip_ratio + gop_n - 1)
    sz = np.full(n_frames, p_bits)
    sz[(np.arange(n_frames) - phase) % gop_n == 0] = ip_ratio * p_bits
    return np.round(sz).astype(np.int64)


def make_traffic(rng, n_hp, n_be, rate_hp_bps, rate_be_bps, t_end_ms, scheduler,
                 poisson=False, sched_delay_ms=None, fps=None, gop_n=1, ip_ratio=1.0,
                 gop_align="random"):
    """Frames of n_hp HP and n_be BE cameras. fps frames/s, random phase.
    gop_n, ip_ratio: IPPP group of pictures (gop_n = 1 or ip_ratio = 1 gives constant frame size).
    gop_align: 'random' (independent GOP phase per camera), 'aligned' (all HP cameras send their
    I frames in the same frame period) or 'staggered' (HP cameras spread evenly over the GOP).

    scheduler: 'SP' (queue 0 = HP, queue 1 = BE) or 'FCFS' (one queue, arrival order).
    """
    fps = V("fps") if fps is None else fps
    sd = V("sched_delay_ms") if sched_delay_ms is None else sched_delay_ms
    t_list, s_list, c_list = [], [], []
    for c, (n, rate) in enumerate(((n_hp, rate_hp_bps), (n_be, rate_be_bps))):
        fsize = int(round(rate / fps))
        gopm = gop_n > 1 and ip_ratio != 1.0
        ph0 = rng.uniform(0, 1e3 / fps) if gopm else 0.0
        g0 = int(rng.integers(0, gop_n)) if gopm else 0
        for j in range(n):
            if poisson:
                lam = fps / 1e3
                k = int(t_end_ms * lam * 1.2) + 50
                tt = np.cumsum(rng.exponential(1 / lam, k))
                tt = tt[tt < t_end_ms]
            elif c == 0 and gop_align in ("aligned", "staggered") and gopm:
                tt = ph0 + 0.5 * j + np.arange(0, t_end_ms, 1e3 / fps)
                tt = tt[tt < t_end_ms]
            else:
                tt = rng.uniform(0, 1e3 / fps) + np.arange(0, t_end_ms, 1e3 / fps)
                tt = tt[tt < t_end_ms]
            if not gopm:
                sz = np.full(tt.size, fsize, np.int64)
            else:
                if c == 0 and gop_align == "aligned":
                    gph = g0
                elif c == 0 and gop_align == "staggered":
                    gph = (g0 + (j * gop_n) // max(n, 1)) % gop_n
                else:
                    gph = int(rng.integers(0, gop_n))
                sz = gop_sizes(tt.size, rate / fps, gop_n, ip_ratio, gph)
            t_list.append(tt)
            s_list.append(sz)
            c_list.append(np.full(tt.size, c, np.int64))
    if not t_list:
        z = np.zeros(0)
        return dict(arr=z, size=z.astype(np.int64), cls=z.astype(np.int64))
    arr = np.concatenate(t_list)
    size = np.concatenate(s_list)
    cls = np.concatenate(c_list)
    o = np.argsort(arr, kind="stable")
    arr, size, cls = arr[o], size[o], cls[o]
    elig = np.ceil(arr + sd).astype(np.int64)
    idx = np.arange(arr.size)
    if scheduler == "SP":
        q0, q1 = idx[cls == 0], idx[cls == 1]
        disc = np.array([V("disc_hp_ms"), V("disc_be_ms")])
    elif scheduler == "FCFS":
        q0, q1 = idx, idx[:0]
        disc = np.array([V("disc_be_ms"), V("disc_be_ms")])
    else:
        raise ValueError(scheduler)
    qarr = np.concatenate([q0, q1]).astype(np.int64)
    qstart = np.array([0, q0.size], np.int64)
    qlen = np.array([q0.size, q1.size], np.int64)
    qid = np.zeros(arr.size, np.int64)
    qpos = np.zeros(arr.size, np.int64)
    qid[q0] = 0
    qpos[q0] = np.arange(q0.size)
    if q1.size:
        qid[q1] = 1
        qpos[q1] = np.arange(q1.size)
    return dict(arr=arr, size=size, cls=cls, elig=elig, qarr=qarr, qstart=qstart,
                qlen=qlen, qid=qid, qpos=qpos, disc=disc)


def run_seed(cfg):
    """Run one seed; cfg["ovr"] (optional) overrides entries of params.P for this run only."""
    ovr = cfg.get("ovr") or {}
    saved = {k: prm.P[k]["value"] for k in ovr}
    try:
        for k, val in ovr.items():
            prm.P[k]["value"] = val
        return _run_seed(cfg)
    finally:
        for k, val in saved.items():
            prm.P[k]["value"] = val


def _run_seed(cfg):
    """cfg: dict with speed, isd, seed, scheduler, n_hp, n_be, rate_hp, rate_be (bit/s),
    fullbuf, trace, optional t_sim_s, fixed_cap_bits, poisson, harq, ho, sched_delay_ms."""
    speed = cfg["speed"]
    v_mps = speed / 3.6
    seed = int(cfg["seed"])
    rng = np.random.default_rng(seed)
    if "t_sim_s" in cfg:
        t_sim_ms = int(cfg["t_sim_s"] * 1e3)
    else:
        t_sim_ms = int(V("track_km") * 1e3 / v_mps * 1e3)
    t_arr_end = t_sim_ms - V("drain_s") * 1e3
    fixed = 1 if cfg.get("fixed_cap_bits") else 0
    if cfg.get("fullbuf"):
        tr = make_traffic(rng, 1, 0, 1e3, 0, 1.0, "SP")  # dummy single frame
    else:
        tr = make_traffic(rng, cfg["n_hp"], cfg["n_be"], cfg["rate_hp"], cfg["rate_be"],
                          t_arr_end, cfg["scheduler"], cfg.get("poisson", False),
                          cfg.get("sched_delay_ms"), cfg.get("fps"), cfg.get("gop_n", 1),
                          cfg.get("ip_ratio", 1.0), cfg.get("gop_align", "random"))
    x0 = rng.uniform(0, cfg["isd"]) if cfg.get("x0") is None else cfg["x0"]
    out = simulate(t_sim_ms, v_mps, float(cfg["isd"]), float(x0), seed, pack(speed, cfg.get("force_los", 0.0), cfg.get("t_ho_ms")),
                   ipack(fixed, cfg.get("harq", 1), cfg.get("ho", 1), 1 if cfg.get("fullbuf") else 0,
                         cfg.get("dec_delay_ms")),
                   int(cfg.get("fixed_cap_bits", 0)),
                   tr["arr"], tr["size"], tr["cls"], tr["elig"], tr["qarr"], tr["qstart"],
                   tr["qlen"], tr["qid"], tr["qpos"], tr["disc"], bool(cfg.get("trace", False)))
    done, lost, delivered, n_first, n_nack, n_ho, b0, b1, sinr, hof, cap, dlv = out
    res = dict(cfg=cfg, t_sim_ms=t_sim_ms, delivered=delivered.copy(), n_first=n_first,
               n_nack=n_nack, n_ho=n_ho, x0=float(x0), v_mps=v_mps)
    if cfg.get("fullbuf"):
        res["capacity_bps"] = delivered[0] / (t_sim_ms * 1e-3)
        if cfg.get("trace"):
            res.update(trace_sinr=sinr, trace_del=dlv, trace_ho=hof)
        return res
    delay = done - tr["arr"]
    delay[(lost == 1) | np.isnan(done)] = np.inf
    w = (tr["arr"] >= V("warmup_s") * 1e3) & (tr["arr"] < t_arr_end)
    res["delay_hp"] = delay[w & (tr["cls"] == 0)]
    res["delay_be"] = delay[w & (tr["cls"] == 1)]
    res["arr_hp"] = tr["arr"][w & (tr["cls"] == 0)]
    span_s = (t_arr_end - V("warmup_s") * 1e3) * 1e-3
    res["thr_be_bps"] = delivered[1] / (t_sim_ms * 1e-3)
    res["thr_hp_bps"] = delivered[0] / (t_sim_ms * 1e-3)
    res["span_s"] = span_s
    if cfg.get("trace"):
        res.update(trace_buf_hp=b0, trace_buf_be=b1, trace_sinr=sinr, trace_ho=hof, trace_cap=cap,
                   arr_all=tr["arr"], cls_all=tr["cls"], delay_all=delay)
    return res


def run_many(cfgs, procs=None):
    procs = procs or min(4, os.cpu_count() or 1)
    if procs == 1:
        return [run_seed(c) for c in cfgs]
    with Pool(procs) as pool:
        return pool.map(run_seed, cfgs, chunksize=1)


def seeds():
    return list(V("seeds"))


def ci95(x):
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    if x.size < 2:
        return float(np.mean(x)) if x.size else float("nan"), float("nan")
    m = float(np.mean(x))
    h = float(sst.t.ppf(0.975, x.size - 1) * np.std(x, ddof=1) / math.sqrt(x.size))
    return m, h


def pct(d, q):
    """Percentile that counts lost/late-dropped frames (inf) as larger than any delay."""
    d = np.sort(np.asarray(d, float))
    if d.size == 0:
        return np.nan
    i = min(int(math.ceil(q / 100.0 * d.size)) - 1, d.size - 1)
    return float(d[max(i, 0)])


def hp_metrics(delays, budget_ms=None):
    """Metrics of one delay sample (ms): share within budget, P95, P99.9, mean of delivered."""
    b = prm.radio_budget_ms() if budget_ms is None else budget_ms
    d = np.asarray(delays, float)
    if d.size == 0:
        return dict(rel=np.nan, p95=np.nan, p999=np.nan, mean=np.nan, n=0, lost=0)
    fin = d[np.isfinite(d)]
    return dict(rel=float(np.mean(d <= b)), p95=pct(d, 95), p999=pct(d, 99.9),
                mean=float(fin.mean()) if fin.size else np.nan, n=int(d.size),
                lost=int(np.sum(~np.isfinite(d))))


def capacity(speed, isd, seed_list=None):
    """Mean full-buffer uplink throughput (bit/s) per seed, including HARQ and handover."""
    sl = seed_list or seeds()
    rs = run_many([dict(speed=speed, isd=isd, seed=s, fullbuf=True) for s in sl])
    return np.array([r["capacity_bps"] for r in rs])


def load_cfgs(speed, isd, scheduler, n_hp, n_be, rate_hp, rate_be, seed_list=None, **kw):
    sl = seed_list or seeds()
    return [dict(speed=speed, isd=isd, seed=s, scheduler=scheduler, n_hp=n_hp, n_be=n_be,
                 rate_hp=rate_hp, rate_be=rate_be, **kw) for s in sl]
