"""MDPI figure style: full page width 18.46 cm (mdpi.cls), text >= 8 pt, 600 dpi,
colour-blind-safe Okabe-Ito colours plus distinct line styles and markers."""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

CM = 1 / 2.54
WIDTH_FULL = 18.46 * CM
DPI = 600

OKABE = dict(blue="#0072B2", orange="#E69F00", green="#009E73", vermillion="#D55E00",
             sky="#56B4E9", purple="#CC79A7", yellow="#F0E442", black="#000000", grey="#7F7F7F")


def apply():
    plt.rcParams.update({
        "font.family": ["Carlito", "DejaVu Sans"], "mathtext.fontset": "custom", "mathtext.rm": "Carlito", "mathtext.it": "Carlito:italic",
        "font.size": 8, "axes.titlesize": 8, "axes.labelsize": 8,
        "xtick.labelsize": 8, "ytick.labelsize": 8, "legend.fontsize": 8,
        "axes.linewidth": 0.6, "lines.linewidth": 1.2, "lines.markersize": 4,
        "grid.linewidth": 0.4, "grid.color": "#D0D0D0", "axes.grid": True,
        "legend.frameon": False, "savefig.dpi": DPI, "figure.dpi": 150,
        "pdf.fonttype": 42, "svg.fonttype": "none",
    })


def save(fig, outdir, name):
    os.makedirs(outdir, exist_ok=True)
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(outdir, f"{name}.{ext}"), dpi=DPI, bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)


def panel_label(ax, s):
    ax.text(-0.02, 1.02, s, transform=ax.transAxes, ha="right", va="bottom", fontsize=8, fontweight="bold")
