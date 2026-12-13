"""TTI-level LTE-R uplink simulator for one train (numba-compiled).

One call simulates one seed: the train runs along a straight track past base
stations every ISD metres (50 m from the track). Each 1 ms TTI the serving link
gets a SINR from 3GPP TR 38.901 RMa path loss, spatially correlated LOS state and
shadowing, Ricean/Rayleigh fast fading (sum of sinusoids, Doppler f_D) and a
Doppler ICI term. The scheduler picks a spectral efficiency from the SINR seen
la_delay TTIs earlier plus an outer-loop offset (TR 36.942 attenuated Shannon
bound), fills one transport block from the TAT queues (strict priority: HP
queue first; FCFS: one queue in arrival order) and the block succeeds if the
actual SINR reaches the SINR the chosen rate needs. Failed blocks are resent
after the HARQ RTT with chase combining. A geometric handover at each cell
border interrupts the uplink for t_ho ms; pending HARQ data goes back to the
queue (lossless handover).
"""
import math
import numpy as np
from numba import njit

TWO_PI = 2.0 * math.pi


@njit(cache=True)
def _phi(x):
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


@njit(cache=True)
def _pl_rma(d2d, d3d, fc_ghz, h_bs, h_ut, h_bld, w_st, los):
    """3GPP TR 38.901 RMa path loss (dB). Returns (PL, breakpoint flag)."""
    fc_hz = fc_ghz * 1e9
    d_bp = TWO_PI * h_bs * h_ut * fc_hz / 299792458.0
    a1 = min(0.03 * h_bld ** 1.72, 10.0)
    a2 = min(0.044 * h_bld ** 1.72, 14.77)

    def pl1(d):
        return (20.0 * math.log10(40.0 * math.pi * d * fc_ghz / 3.0) + a1 * math.log10(d)
                - a2 + 0.002 * math.log10(h_bld) * d)

    if d2d <= d_bp:
        pl_los = pl1(d3d)
        beyond = 0
    else:
        pl_los = pl1(d_bp) + 40.0 * math.log10(d3d / d_bp)
        beyond = 1
    if los:
        return pl_los, beyond
    pl_n = (161.04 - 7.1 * math.log10(w_st) + 7.5 * math.log10(h_bld)
            - (24.37 - 3.7 * (h_bld / h_bs) ** 2) * math.log10(h_bs)
            + (43.42 - 3.1 * math.log10(h_bs)) * (math.log10(d3d) - 3.0)
            + 20.0 * math.log10(fc_ghz)
            - (3.2 * (math.log10(11.75 * h_ut)) ** 2 - 4.97))
    return max(pl_los, pl_n), beyond


@njit(cache=True)
def simulate(n_tti, v_mps, isd, x0, seed, rp, ip, fixed_cap_bits,
             arr, size, cls, elig, qarr, qstart, qlen, qid, qpos, disc,
             trace_on):
    """Run one seed.

    rp (float64[:]) radio parameters, ip (int64[:]) integer switches, see pack() in sim.py.
    Traffic: frames sorted by arrival; qarr holds the frame indices of queue 0 then queue 1
    (qstart/qlen give the slices); qid/qpos map a frame to its queue and position; disc[c]
    is the discard timer (ms) of class c.
    Returns done time (ms, NaN if never completed), lost flag, delivered bits per class,
    first-transmission count, NACK count, handover count and optional traces.
    """
    np.random.seed(seed)
    (fc_ghz, p_tx, g_bs, g_ue, noise_dbm, h_bs, h_ut, d_track, h_bld, w_st,
     k_los_db, sf_l1, sf_l2, sf_n, dc_los, dc_sfl, dc_sfn,
     fd, ici_sir, bw_hz, alpha, sinr_min_db, se_max,
     bler_t, olla_step, olla_min, olla_max, t_ho, force_los) = (
        rp[0], rp[1], rp[2], rp[3], rp[4], rp[5], rp[6], rp[7], rp[8], rp[9],
        rp[10], rp[11], rp[12], rp[13], rp[14], rp[15], rp[16],
        rp[17], rp[18], rp[19], rp[20], rp[21], rp[22],
        rp[23], rp[24], rp[25], rp[26], rp[27], rp[28])
    (la_delay, harq_rtt, harq_max_tx, dec_delay, n_sin,
     fixed_mode, harq_on, ho_on, fullbuf) = (
        ip[0], ip[1], ip[2], ip[3], ip[4], ip[5], ip[6], ip[7], ip[8])

    nf = arr.shape[0]
    done = np.full(nf, np.nan)
    lost = np.zeros(nf, np.int8)
    unsent = size.copy()
    rem = size.copy()
    started = np.zeros(nf, np.int8)
    head = np.zeros(2, np.int64)
    buf = np.zeros(2)
    delivered = np.zeros(2)
    ap = 0  # arrival pointer

    # HARQ processes
    KS = 16
    due = np.full(harq_rtt, -1, np.int64)
    ntx = np.zeros(harq_rtt, np.int64)
    sacc = np.zeros(harq_rtt)
    sreq = np.zeros(harq_rtt)
    nseg = np.zeros(harq_rtt, np.int64)
    segf = np.zeros((harq_rtt, KS), np.int64)
    segb = np.zeros((harq_rtt, KS), np.int64)
    fb_bits = np.zeros(harq_rtt)  # full-buffer bits in the block

    hist = np.zeros(16)  # SINR history (linear), ring buffer
    olla = 0.0
    n_first = 0
    n_nack = 0
    n_ho = 0

    ntr = n_tti if trace_on else 1
    tr_buf0 = np.zeros(ntr)
    tr_buf1 = np.zeros(ntr)
    tr_sinr = np.zeros(ntr)
    tr_ho = np.zeros(ntr, np.int8)
    tr_cap = np.zeros(ntr)
    tr_del = np.zeros(ntr)

    k_los = 10.0 ** (k_los_db / 10.0)
    dx = v_mps * 1e-3
    rho_los = math.exp(-dx / dc_los)
    rho_sfl = math.exp(-dx / dc_sfl)
    rho_sfn = math.exp(-dx / dc_sfn)
    alpha_n = np.zeros(n_sin)
    phi_n = np.zeros(n_sin)
    kcur = -999999
    g_los = 0.0
    g_sf = 0.0
    phi0 = 0.0
    ho_end = -1

    for t in range(n_tti):
        ts = t * 1e-3
        # ---- arrivals into the TAT buffer (trace bookkeeping) ----
        while ap < nf and elig[ap] <= t:
            buf[cls[ap]] += size[ap]
            ap += 1

        # ---- channel ----
        if fixed_mode == 0:
            x = x0 + v_mps * ts
            k = int(math.floor(x / isd + 0.5))
            if k != kcur:
                if kcur != -999999 and ho_on == 1:
                    ho_end = t + int(t_ho)
                    n_ho += 1
                    # lossless handover: pending HARQ data back to the queues
                    for p in range(harq_rtt):
                        if due[p] >= 0:
                            for s in range(nseg[p]):
                                f = segf[p, s]
                                if fullbuf == 0 and lost[f] == 0:
                                    unsent[f] += segb[p, s]
                                    q = qid[f]
                                    if qpos[f] < head[q]:
                                        head[q] = qpos[f]
                                    buf[cls[f]] += segb[p, s]
                            due[p] = -1
                            nseg[p] = 0
                kcur = k
                g_los = np.random.randn()
                g_sf = np.random.randn()
                th = np.random.rand()
                for n in range(n_sin):
                    alpha_n[n] = TWO_PI * (n + th) / n_sin
                    phi_n[n] = TWO_PI * np.random.rand()
                phi0 = TWO_PI * np.random.rand()
            xb = kcur * isd
            d2d = math.sqrt((x - xb) ** 2 + d_track ** 2)
            d3d = math.sqrt(d2d ** 2 + (h_bs - h_ut) ** 2)
            g_los = rho_los * g_los + math.sqrt(1.0 - rho_los ** 2) * np.random.randn()
            pr_los = 1.0 if d2d <= 10.0 else math.exp(-(d2d - 10.0) / 1000.0)
            los = (_phi(g_los) < pr_los) or force_los > 0.5
            pl, beyond = _pl_rma(d2d, d3d, fc_ghz, h_bs, h_ut, h_bld, w_st, los)
            if los:
                rsf = rho_sfl
                sig = sf_l2 if beyond == 1 else sf_l1
            else:
                rsf = rho_sfn
                sig = sf_n
            g_sf = rsf * g_sf + math.sqrt(1.0 - rsf ** 2) * np.random.randn()
            # fast fading
            re = 0.0
            im = 0.0
            for n in range(n_sin):
                a = TWO_PI * fd * math.cos(alpha_n[n]) * ts + phi_n[n]
                re += math.cos(a)
                im += math.sin(a)
            re /= math.sqrt(n_sin)
            im /= math.sqrt(n_sin)
            if los:
                cth = (xb - x) / d2d
                psi = TWO_PI * fd * cth * ts + phi0
                kk = k_los
                gain = ((math.sqrt(kk / (kk + 1.0)) * math.cos(psi) + math.sqrt(1.0 / (kk + 1.0)) * re) ** 2
                        + (math.sqrt(kk / (kk + 1.0)) * math.sin(psi) + math.sqrt(1.0 / (kk + 1.0)) * im) ** 2)
            else:
                gain = re * re + im * im
            gain = max(gain, 1e-6)
            snr_db = p_tx + g_bs + g_ue - pl - sig * g_sf + 10.0 * math.log10(gain) - noise_dbm
            snr = 10.0 ** (snr_db / 10.0)
            sinr = 1.0 / (1.0 / snr + 1.0 / ici_sir)
        else:
            sinr = 1e9
        hist[t % 16] = sinr
        in_ho = (t < ho_end)
        if trace_on:
            tr_sinr[t] = 10.0 * math.log10(sinr)
            tr_ho[t] = 1 if in_ho else 0
            tr_buf0[t] = buf[0]
            tr_buf1[t] = buf[1]
        if in_ho:
            continue

        p = t % harq_rtt
        # ---- HARQ retransmission ----
        if due[p] == t:
            ntx[p] += 1
            sacc[p] += sinr
            if sacc[p] >= sreq[p]:
                for s in range(nseg[p]):
                    f = segf[p, s]
                    if fullbuf == 1:
                        delivered[0] += segb[p, s]
                        if trace_on:
                            tr_del[t] += segb[p, s]
                    elif lost[f] == 0:
                        rem[f] -= segb[p, s]
                        delivered[cls[f]] += segb[p, s]
                        if rem[f] == 0:
                            done[f] = t + 1 + dec_delay
                due[p] = -1
                nseg[p] = 0
            elif ntx[p] >= harq_max_tx:
                for s in range(nseg[p]):
                    if fullbuf == 0:
                        lost[segf[p, s]] = 1
                due[p] = -1
                nseg[p] = 0
            else:
                due[p] = t + harq_rtt
            if trace_on:
                tr_cap[t] = 0.0
            continue

        # ---- new transport block ----
        if fixed_mode == 1:
            tb = fixed_cap_bits
            req = 0.0
        else:
            est = hist[(t - la_delay) % 16] if t >= la_delay else sinr
            est_db = 10.0 * math.log10(est) + olla
            if est_db < sinr_min_db:
                continue
            se = min(alpha * math.log2(1.0 + 10.0 ** (est_db / 10.0)), se_max)
            tb = int(se * bw_hz * 1e-3)
            req = 2.0 ** (se / alpha) - 1.0
        if trace_on:
            tr_cap[t] = tb
        left = tb
        ns = 0
        if fullbuf == 1:
            segf[p, 0] = 0
            segb[p, 0] = tb
            ns = 1
            left = 0
        else:
            for q in range(2):
                h = head[q]
                while left > 0 and h < qlen[q] and ns < KS:
                    f = qarr[qstart[q] + h]
                    if elig[f] > t:
                        break
                    if unsent[f] == 0:
                        h += 1
                        continue
                    if started[f] == 0 and (t - arr[f]) > disc[cls[f]]:
                        lost[f] = 1
                        buf[cls[f]] -= unsent[f]
                        unsent[f] = 0
                        h += 1
                        continue
                    take = min(unsent[f], left)
                    segf[p, ns] = f
                    segb[p, ns] = take
                    ns += 1
                    unsent[f] -= take
                    buf[cls[f]] -= take
                    started[f] = 1
                    left -= take
                    if unsent[f] == 0:
                        h += 1
                head[q] = h
        if ns == 0:
            continue
        nseg[p] = ns
        n_first += 1
        ok = (sinr >= req) or harq_on == 0
        if fixed_mode == 0:
            if ok:
                olla += olla_step * bler_t / (1.0 - bler_t)
            else:
                olla -= olla_step
            olla = min(max(olla, olla_min), olla_max)
        if ok:
            for s in range(ns):
                f = segf[p, s]
                if fullbuf == 1:
                    delivered[0] += segb[p, s]
                    if trace_on:
                        tr_del[t] += segb[p, s]
                elif lost[f] == 0:
                    rem[f] -= segb[p, s]
                    delivered[cls[f]] += segb[p, s]
                    if rem[f] == 0:
                        done[f] = t + 1 + dec_delay
            nseg[p] = 0
        else:
            n_nack += 1
            ntx[p] = 1
            sacc[p] = sinr
            sreq[p] = req
            due[p] = t + harq_rtt

    return (done, lost, delivered, n_first, n_nack, n_ho,
            tr_buf0, tr_buf1, tr_sinr, tr_ho, tr_cap, tr_del)
