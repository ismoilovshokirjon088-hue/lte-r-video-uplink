"""Table 3: simulation parameters and their sources, generated from common/params.py.
Usage: python table3_parameters/make_table.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import params as prm, io

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs")


def show(x):
    if isinstance(x, tuple):
        return " / ".join(f"{e:g}" if isinstance(e, float) else str(e) for e in x) if len(x) < 10 else f"{x[0]}-{x[-1]} ({len(x)} values)"
    return f"{x:g}" if isinstance(x, float) else str(x)


def main():
    rows = [[k, show(d["value"]), d["unit"], d["source"], d["status"]] for k, d in prm.P.items()]
    derived = [
        ["noise_power_dbm", f"{prm.noise_dbm():.1f}", "dBm", "kTB over 4.5 MHz + NF", "derived"],
        ["radio_budget_ms", f"{prm.radio_budget_ms():g}", "ms", "100 ms - T_net - T_fixed", "derived"],
    ] + [[f"doppler_{s:.0f}kmh", f"{prm.doppler_hz(s):.1f} Hz; T_c {prm.coherence_ms(s):.2f} ms; ICI SIR {10*__import__('math').log10(prm.ici_sir_lin(s)):.1f} dB",
          "-", "Eq. (5); ICI bound (pi fD Ts)^2/3", "derived"] for s in prm.v("speeds_kmh")]
    rows += derived
    io.write_csv(os.path.join(OUT, "table3_parameters.csv"), rows, ["parameter", "value", "unit", "source", "status"])
    with open(os.path.join(OUT, "table3_parameters.md"), "w") as f:
        f.write("| Parameter | Value | Unit | Source | Status |\n|---|---|---|---|---|\n")
        for r in rows:
            f.write("| " + " | ".join(str(c) for c in r) + " |\n")
    print(f"{len(rows)} rows; to_verify: {sum(r[4] == 'to_verify' for r in rows)}; assumptions: {sum(r[4] == 'assumption' for r in rows)}")


if __name__ == "__main__":
    main()
