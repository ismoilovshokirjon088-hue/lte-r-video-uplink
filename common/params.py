"""Simulation parameters, each with its source and verification status.

Every number used by the simulator is defined here and only here. Table 3 of the
manuscript is generated from this list (see table3_parameters/). Status values:
  verified   - value read in the source (or an official copy)
  to_verify  - standard value, must be checked against the official text before submission
  derived    - computed from other entries
  assumption - modelling choice of this study, stated as such in Sec. 3.4
"""
import math

C_LIGHT = 299_792_458.0

P = {}
def _p(key, value, unit, source, status, note=""):
    P[key] = dict(value=value, unit=unit, source=source, status=status, note=note)

# --- Service targets ---------------------------------------------------------
_p("target_delay_ms", 100.0, "ms", "3GPP TS 22.289, Table 5.2.2-1 (critical video, up to 500 km/h)", "verified")
_p("target_reliability", 0.999, "-", "3GPP TS 22.289, Table 5.2.2-1", "verified")
_p("t_net_ms", 20.0, "ms", "3GPP TS 23.203, note to Table 6.1.7 (core-to-eNodeB share of the PDB)", "to_verify")
_p("t_fixed_ms", 0.0, "ms", "T_acq + T_agg + T_proc: no cited value yet; 0 ms gives the best case and the slack reported is the allowance left for these terms", "assumption",
   "to be replaced when a cited value exists")

# --- Radio -------------------------------------------------------------------
_p("fc_ghz", 0.8772, "GHz", "Centre of the 874.4-880 MHz uplink, CEPT Report 74", "derived")
_p("n_rb", 25, "RB", "5 MHz LTE, 3GPP TS 36.101 Table 5.6-1; 2x5 MHz in CEPT Report 74", "verified")
_p("bw_hz", 25 * 180e3, "Hz", "25 RB x 180 kHz", "derived")
_p("scs_hz", 15e3, "Hz", "LTE subcarrier spacing, 3GPP TS 36.211", "to_verify")
_p("p_tx_dbm", 31.0, "dBm", "Cab radio maximum power, CEPT Report 74; single train per cell transmits at maximum power", "verified")
_p("g_bs_dbi", 15.0, "dBi", "BS antenna gain incl. feeder loss, 3GPP TR 36.942 (macro)", "verified")
_p("g_ue_dbi", 0.0, "dBi", "Terminal antenna gain, 3GPP TR 36.942", "verified")
_p("nf_bs_db", 5.0, "dB", "BS noise figure, 3GPP TR 36.942", "verified")
_p("n0_dbm_hz", -174.0, "dBm/Hz", "Thermal noise density", "verified")
_p("h_bs_m", 35.0, "m", "RMa default BS height, 3GPP TR 38.901 Table 7.2-3", "verified")
_p("h_ut_m", 4.0, "m", "Roof antenna height of the train (inside RMa range 1-10 m)", "assumption")
_p("d_track_m", 50.0, "m", "BS-to-track distance, 3GPP TS 36.104 Annex B.3 Scenario 1", "verified")
_p("h_bld_m", 5.0, "m", "RMa default average building height", "to_verify")
_p("w_street_m", 20.0, "m", "RMa default street width", "to_verify")
_p("k_los_db", 7.0, "dB", "RMa LOS Ricean K-factor (mean), 3GPP TR 38.901 Table 7.5-6", "to_verify")
_p("sf_los1_db", 4.0, "dB", "RMa LOS shadow-fading std before breakpoint, TR 38.901 Table 7.4.1-1", "verified")
_p("sf_los2_db", 6.0, "dB", "RMa LOS shadow-fading std after breakpoint, TR 38.901 Table 7.4.1-1", "verified")
_p("sf_nlos_db", 8.0, "dB", "RMa NLOS shadow-fading std, TR 38.901 Table 7.4.1-1", "verified")
_p("dcorr_los_m", 60.0, "m", "RMa LOS-state correlation distance, TR 38.901 Table 7.6.3.1-2", "to_verify")
_p("dcorr_sf_los_m", 37.0, "m", "RMa LOS shadow-fading correlation distance, TR 38.901 Table 7.5-6", "to_verify")
_p("dcorr_sf_nlos_m", 120.0, "m", "RMa NLOS shadow-fading correlation distance, TR 38.901 Table 7.5-6", "to_verify")
_p("n_sinusoids", 16, "-", "Sum-of-sinusoids Rayleigh/Rice generator (Clarke spectrum); flat fading over 4.5 MHz", "assumption")

# --- Link adaptation and HARQ ------------------------------------------------
_p("alpha", 0.4, "-", "Uplink attenuated Shannon bound, 3GPP TR 36.942 Annex A.2", "to_verify")
_p("sinr_min_db", -10.0, "dB", "Uplink attenuated Shannon bound, TR 36.942 Annex A.2", "to_verify")
_p("se_max", 2.0, "bit/s/Hz", "Uplink attenuated Shannon bound, TR 36.942 Annex A.2", "to_verify")
_p("la_delay_ms", 4, "ms", "CSI age at transmission: UL grant in n, PUSCH in n+4, 3GPP TS 36.213 Sec. 8", "to_verify")
_p("harq_rtt_ms", 8, "ms", "Synchronous UL HARQ, 8 processes, FDD, TS 36.213 / TS 36.321", "to_verify")
_p("harq_max_tx", 4, "-", "Maximum transmissions per transport block, TS 36.321 (maxHARQ-Tx configurable; 4 used)", "assumption")
_p("bler_target", 0.10, "-", "First-transmission BLER target (CQI definition at 0.1, TS 36.213 Sec. 7.2.3)", "to_verify")
_p("olla_step_db", 0.5, "dB", "Outer-loop link adaptation step on NACK", "assumption")
_p("olla_min_db", -15.0, "dB", "OLLA offset lower clip", "assumption")
_p("olla_max_db", 3.0, "dB", "OLLA offset upper clip", "assumption")
_p("dec_delay_ms", 3, "ms", "eNodeB decoding allowance after the TTI (HARQ-ACK at n+4, TS 36.213)", "to_verify")
_p("sched_delay_ms", 4, "ms", "T_sched: data waits for the grant based on the buffer status report (n+4 timing); SR cycle not modelled", "assumption")

# --- Mobility and handover ---------------------------------------------------
_p("speed_stress_kmh", 350.0, "km/h", "Headline stress case, inside the TS 22.289 range up to 500 km/h", "verified")
_p("speed_fleet_kmh", 250.0, "km/h", "Maximum speed of the current 7-car Hyundai Rotem train in Uzbekistan (Railway Gazette)", "verified")
_p("isd_base_m", 3000.0, "m", "Baseline inter-site distance (authors' design choice)", "assumption")
_p("speeds_kmh", (150.0, 250.0, 350.0), "km/h", "250 km/h = maximum of the current 7-car train (Railway Gazette); 350 km/h = stress case inside TS 22.289 range up to 500 km/h", "verified")
_p("speeds_sweep_kmh", tuple(float(x) for x in range(150, 351, 25)), "km/h", "Continuous sweep 150-350 km/h in 25 km/h steps (includes 250 km/h fleet maximum and 350 km/h stress case)", "assumption")
_p("isd_sweep_m", tuple(1000.0 + 500.0 * i for i in range(9)), "m", "ISD sweep 1-5 km in 0.5 km steps", "assumption")
_p("isd_m", (1000.0, 3000.0, 5000.0), "m", "3 km baseline; 1 km = TS 36.104 Annex B.3 geometry; 5 km sensitivity", "assumption")
_p("t_ho_ms", 50.0, "ms", "Handover interruption, TS 36.133 Sec. 5.1.2.1.2: T_search (0, known cell) + T_IU (up to 30 ms) + 20 ms; upper value used", "to_verify")
_p("track_km", 15.0, "km", "Track length simulated per seed (whole number of cells for 1, 3, 5 km)", "assumption")

# --- Traffic -----------------------------------------------------------------
_p("n_cam", 16, "-", "2 outward-facing cab cameras (HP) + 14 saloon cameras (BE), 2 per car", "verified")
_p("n_hp", 2, "-", "HP = cab cameras; S6 sweeps 1-16", "verified")
_p("fps", 30.0, "1/s", "1080p at 30 fps, 3GPP TR 26.925 Sec. 5.4.1", "verified")
_p("bitrate_levels_mbps", (1.5, 3.0, 4.5), "Mbit/s", "TR 26.925 Sec. 5.4.1 H.264 1080p30 (3/6/9) halved for HEVC (Ohm et al. 2012)", "derived")
_p("bitrate_sweep_mbps", (0.25, 0.5, 0.75, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0), "Mbit/s", "Per-camera bitrate sweep for the speed x load map (spans the three levels and the HP-only saturation point)", "assumption")
_p("bitrate_ref_mbps", 3.0, "Mbit/s", "Reference level", "derived")
_p("disc_hp_ms", 100.0, "ms", "PDCP discard for the HP bearer = PDB of QCI 67, TS 23.203 Table 6.1.7", "to_verify")
_p("disc_be_ms", 300.0, "ms", "PDCP discard for the BE bearer = PDB of QCI 8 (also QCI 6, 9), TS 23.203 Table 6.1.7", "to_verify")

# --- Statistics --------------------------------------------------------------
_p("seeds", tuple(range(1001, 1031)), "-", "30 independent seeds", "assumption")
_p("warmup_s", 2.0, "s", "Frames generated in the first 2 s are discarded", "assumption")
_p("drain_s", 1.0, "s", "Simulation continues 1 s after the last counted frame", "assumption")


def v(key):
    return P[key]["value"]


def radio_budget_ms():
    """Delay left for the radio segment: 100 ms - T_net - fixed onboard terms."""
    return v("target_delay_ms") - v("t_net_ms") - v("t_fixed_ms")


def doppler_hz(speed_kmh):
    return speed_kmh / 3.6 * v("fc_ghz") * 1e9 / C_LIGHT


def coherence_ms(speed_kmh):
    return 0.423 / doppler_hz(speed_kmh) * 1e3


def ici_sir_lin(speed_kmh):
    """Upper bound on Doppler ICI power, (pi*fD*Ts)^2/3 (Russell and Stuber; Li and Cimini)."""
    x = math.pi * doppler_hz(speed_kmh) / v("scs_hz")
    return 3.0 / (x * x)


def noise_dbm():
    return v("n0_dbm_hz") + 10 * math.log10(v("bw_hz")) + v("nf_bs_db")
