| Parameter | Value | Unit | Source | Status |
|---|---|---|---|---|
| target_delay_ms | 100 | ms | 3GPP TS 22.289, Table 5.2.2-1 (critical video, up to 500 km/h) | verified |
| target_reliability | 0.999 | - | 3GPP TS 22.289, Table 5.2.2-1 | verified |
| t_net_ms | 20 | ms | 3GPP TS 23.203, note to Table 6.1.7 (core-to-eNodeB share of the PDB) | to_verify |
| t_fixed_ms | 0 | ms | T_acq + T_agg + T_proc: no cited value yet; 0 ms gives the best case and the slack reported is the allowance left for these terms | assumption |
| fc_ghz | 0.8772 | GHz | Centre of the 874.4-880 MHz uplink, CEPT Report 74 | derived |
| n_rb | 25 | RB | 5 MHz LTE, 3GPP TS 36.101 Table 5.6-1; 2x5 MHz in CEPT Report 74 | verified |
| bw_hz | 4.5e+06 | Hz | 25 RB x 180 kHz | derived |
| scs_hz | 15000 | Hz | LTE subcarrier spacing, 3GPP TS 36.211 | to_verify |
| p_tx_dbm | 31 | dBm | Cab radio maximum power, CEPT Report 74; single train per cell transmits at maximum power | verified |
| g_bs_dbi | 15 | dBi | BS antenna gain incl. feeder loss, 3GPP TR 36.942 (macro) | verified |
| g_ue_dbi | 0 | dBi | Terminal antenna gain, 3GPP TR 36.942 | verified |
| nf_bs_db | 5 | dB | BS noise figure, 3GPP TR 36.942 | verified |
| n0_dbm_hz | -174 | dBm/Hz | Thermal noise density | verified |
| h_bs_m | 35 | m | RMa default BS height, 3GPP TR 38.901 Table 7.2-3 | verified |
| h_ut_m | 4 | m | Roof antenna height of the train (inside RMa range 1-10 m) | assumption |
| d_track_m | 50 | m | BS-to-track distance, 3GPP TS 36.104 Annex B.3 Scenario 1 | verified |
| h_bld_m | 5 | m | RMa default average building height | to_verify |
| w_street_m | 20 | m | RMa default street width | to_verify |
| k_los_db | 7 | dB | RMa LOS Ricean K-factor (mean), 3GPP TR 38.901 Table 7.5-6 | to_verify |
| sf_los1_db | 4 | dB | RMa LOS shadow-fading std before breakpoint, TR 38.901 Table 7.4.1-1 | verified |
| sf_los2_db | 6 | dB | RMa LOS shadow-fading std after breakpoint, TR 38.901 Table 7.4.1-1 | verified |
| sf_nlos_db | 8 | dB | RMa NLOS shadow-fading std, TR 38.901 Table 7.4.1-1 | verified |
| dcorr_los_m | 60 | m | RMa LOS-state correlation distance, TR 38.901 Table 7.6.3.1-2 | to_verify |
| dcorr_sf_los_m | 37 | m | RMa LOS shadow-fading correlation distance, TR 38.901 Table 7.5-6 | to_verify |
| dcorr_sf_nlos_m | 120 | m | RMa NLOS shadow-fading correlation distance, TR 38.901 Table 7.5-6 | to_verify |
| n_sinusoids | 16 | - | Sum-of-sinusoids Rayleigh/Rice generator (Clarke spectrum); flat fading over 4.5 MHz | assumption |
| alpha | 0.4 | - | Uplink attenuated Shannon bound, 3GPP TR 36.942 Annex A.2 | to_verify |
| sinr_min_db | -10 | dB | Uplink attenuated Shannon bound, TR 36.942 Annex A.2 | to_verify |
| se_max | 2 | bit/s/Hz | Uplink attenuated Shannon bound, TR 36.942 Annex A.2 | to_verify |
| la_delay_ms | 4 | ms | CSI age at transmission: UL grant in n, PUSCH in n+4, 3GPP TS 36.213 Sec. 8 | to_verify |
| harq_rtt_ms | 8 | ms | Synchronous UL HARQ, 8 processes, FDD, TS 36.213 / TS 36.321 | to_verify |
| harq_max_tx | 4 | - | Maximum transmissions per transport block, TS 36.321 (maxHARQ-Tx configurable; 4 used) | assumption |
| bler_target | 0.1 | - | First-transmission BLER target (CQI definition at 0.1, TS 36.213 Sec. 7.2.3) | to_verify |
| olla_step_db | 0.5 | dB | Outer-loop link adaptation step on NACK | assumption |
| olla_min_db | -15 | dB | OLLA offset lower clip | assumption |
| olla_max_db | 3 | dB | OLLA offset upper clip | assumption |
| dec_delay_ms | 3 | ms | eNodeB decoding allowance after the TTI (HARQ-ACK at n+4, TS 36.213) | to_verify |
| sched_delay_ms | 4 | ms | T_sched: data waits for the grant based on the buffer status report (n+4 timing); SR cycle not modelled | assumption |
| speed_stress_kmh | 350 | km/h | Headline stress case, inside the TS 22.289 range up to 500 km/h | verified |
| speed_fleet_kmh | 250 | km/h | Maximum speed of the current 7-car Hyundai Rotem train in Uzbekistan (Railway Gazette) | verified |
| isd_base_m | 3000 | m | Baseline inter-site distance (authors' design choice) | assumption |
| speeds_kmh | 150 / 250 / 350 | km/h | 250 km/h = maximum of the current 7-car train (Railway Gazette); 350 km/h = stress case inside TS 22.289 range up to 500 km/h | verified |
| speeds_sweep_kmh | 150 / 175 / 200 / 225 / 250 / 275 / 300 / 325 / 350 | km/h | Continuous sweep 150-350 km/h in 25 km/h steps (includes 250 km/h fleet maximum and 350 km/h stress case) | assumption |
| isd_sweep_m | 1000 / 1500 / 2000 / 2500 / 3000 / 3500 / 4000 / 4500 / 5000 | m | ISD sweep 1-5 km in 0.5 km steps | assumption |
| isd_m | 1000 / 3000 / 5000 | m | 3 km baseline; 1 km = TS 36.104 Annex B.3 geometry; 5 km sensitivity | assumption |
| t_ho_ms | 50 | ms | Handover interruption, TS 36.133 Sec. 5.1.2.1.2: T_search (0, known cell) + T_IU (up to 30 ms) + 20 ms; upper value used | to_verify |
| track_km | 15 | km | Track length simulated per seed (whole number of cells for 1, 3, 5 km) | assumption |
| n_cam | 16 | - | 2 outward-facing cab cameras (HP) + 14 saloon cameras (BE), 2 per car | verified |
| n_hp | 2 | - | HP = cab cameras; S6 sweeps 1-16 | verified |
| fps | 30 | 1/s | 1080p at 30 fps, 3GPP TR 26.925 Sec. 5.4.1 | verified |
| bitrate_levels_mbps | 1.5 / 3 / 4.5 | Mbit/s | TR 26.925 Sec. 5.4.1 H.264 1080p30 (3/6/9) halved for HEVC (Ohm et al. 2012) | derived |
| bitrate_sweep_mbps | 0.25-5.0 (12 values) | Mbit/s | Per-camera bitrate sweep for the speed x load map (spans the three levels and the HP-only saturation point) | assumption |
| bitrate_ref_mbps | 3 | Mbit/s | Reference level | derived |
| disc_hp_ms | 100 | ms | PDCP discard for the HP bearer = PDB of QCI 67, TS 23.203 Table 6.1.7 | to_verify |
| disc_be_ms | 300 | ms | PDCP discard for the BE bearer = PDB of QCI 8 (also QCI 6, 9), TS 23.203 Table 6.1.7 | to_verify |
| seeds | 1001-1030 (30 values) | - | 30 independent seeds | assumption |
| warmup_s | 2 | s | Frames generated in the first 2 s are discarded | assumption |
| drain_s | 1 | s | Simulation continues 1 s after the last counted frame | assumption |
| noise_power_dbm | -102.5 | dBm | kTB over 4.5 MHz + NF | derived |
| radio_budget_ms | 80 | ms | 100 ms - T_net - T_fixed | derived |
| doppler_150kmh | 121.9 Hz; T_c 3.47 ms; ICI SIR 36.6 dB | - | Eq. (5); ICI bound (pi fD Ts)^2/3 | derived |
| doppler_250kmh | 203.2 Hz; T_c 2.08 ms; ICI SIR 32.2 dB | - | Eq. (5); ICI bound (pi fD Ts)^2/3 | derived |
| doppler_350kmh | 284.5 Hz; T_c 1.49 ms; ICI SIR 29.3 dB | - | Eq. (5); ICI bound (pi fD Ts)^2/3 | derived |
