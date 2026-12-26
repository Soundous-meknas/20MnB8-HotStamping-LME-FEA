"""
Comparison & LME Susceptibility Analysis: 700 °C vs. 850 °C Hot Stamping
20MnB8 U-Channel 3D Coupled Thermal-Mechanical FEA (Abaqus/Explicit)
Replicating Khalatbari & McDermid (2026) — GitHub Portfolio Validation
"""

import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec


def parse_abaqus_rpt(filepath, col_names):
    """Parse Abaqus XY Report (.rpt) and average duplicate timestamps with NoValue."""
    rows = []
    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            parts = line.strip().split()
            if len(parts) != len(col_names):
                continue
            try:
                float(parts[0])
            except ValueError:
                continue
            vals = [np.nan if p == "NoValue" else float(p) for p in parts]
            rows.append(vals)
    df_raw = pd.DataFrame(rows, columns=col_names)
    return df_raw.groupby(col_names[0], as_index=False).mean()


def main():
    # Handle filename spelling gracefully (Bottom vs Battom)
    bot700_file = "Data_700C_Bottom.rpt" if os.path.exists("Data_700C_Bottom.rpt") else "Data_700C_Battom.rpt"

    b700 = parse_abaqus_rpt(bot700_file, ["Time", "Temp", "PEEQ", "MaxPrincipal", "Mises"])
    s700 = parse_abaqus_rpt("Data_700C_Shoulder.rpt", ["Time", "PEEQ", "MaxPrincipal", "Mises", "Temp"])
    e700 = parse_abaqus_rpt("Energy_700C.rpt", ["Time", "ALLIE", "ALLKE"])

    b850 = parse_abaqus_rpt("Data_850C_Bottom.rpt", ["Time", "Temp", "PEEQ", "MaxPrincipal", "Mises"])
    s850 = parse_abaqus_rpt("Data_850C_Shoulder.rpt", ["Time", "Temp", "PEEQ", "MaxPrincipal", "Mises"])
    e850 = parse_abaqus_rpt("Energy_850C.rpt", ["Time", "ALLIE", "ALLKE"])

    # Convert energies from mJ to J
    for df in (e700, e850):
        df["ALLIE_J"] = df["ALLIE"] / 1000.0
        df["ALLKE_J"] = df["ALLKE"] / 1000.0

    # --- Plot 4-Panel Publication-Quality Comparison Figure ---
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 10,
        "axes.titlesize": 11.5,
        "axes.titleweight": "bold",
        "axes.labelsize": 10.5,
        "legend.fontsize": 8.8,
        "lines.linewidth": 2.0,
    })

    fig = plt.figure(figsize=(14.5, 10.0), dpi=300)
    gs = gridspec.GridSpec(2, 2, hspace=0.34, wspace=0.26)

    # Panel (a): Cooling Curves Comparison (Figure 4 Validation)
    ax1 = fig.add_subplot(gs[0, 0])
    ax1.plot(b850["Time"], b850["Temp"], color="#d62728", linestyle="-", label="850 °C — Bottom (N:2221)")
    ax1.plot(s850["Time"], s850["Temp"], color="#ff7f0e", linestyle="--", label="850 °C — Shoulder (N:3629)")
    ax1.plot(b700["Time"], b700["Temp"], color="#1f77b4", linestyle="-", label="700 °C — Bottom (N:2221)")
    ax1.plot(s700["Time"], s700["Temp"], color="#17becf", linestyle="--", label="700 °C — Shoulder (N:3629)")

    ax1.axhline(782.0, color="#8b0000", linestyle=":", linewidth=1.6, label="Fe–Zn Peritectic (782 °C)")
    ax1.axhline(419.5, color="#555555", linestyle=":", linewidth=1.4, label="Zn Melting Point (419.5 °C)")
    ax1.axvline(0.5, color="#666666", linestyle="--", linewidth=1.1, alpha=0.7)
    ax1.axvspan(0, 0.5, color="#f2f2f2", alpha=0.6)
    ax1.text(0.25, 885, "Forming", ha="center", va="center", fontsize=8.5, fontweight="bold", color="#444444")
    ax1.text(3.0, 885, "Die Quenching (5.0 s)", ha="center", va="center", fontsize=8.5, fontweight="bold", color="#444444")

    ax1.set_title("(a) Thermal History & Cooling Curves: 700 °C vs. 850 °C")
    ax1.set_xlabel("Total Time (s)")
    ax1.set_ylabel("Temperature (°C)")
    ax1.set_xlim(0, 5.5)
    ax1.set_ylim(0, 920)
    ax1.grid(True, linestyle="--", alpha=0.35)
    ax1.legend(loc="upper right", frameon=True, framealpha=0.95, fontsize=8.2)

    # Panel (b): LME Susceptibility Window (Max. Principal Stress vs. Temperature during Forming)
    ax2 = fig.add_subplot(gs[0, 1])
    f700 = s700[s700["Time"] <= 0.5]
    f850 = s850[s850["Time"] <= 0.5]

    # Highlight LME-susceptible high-T liquid-Zn window (> 600 C with high tensile stress)
    ax2.axvspan(600, 880, color="#fdecea", alpha=0.75, label="High-T LME Risk Window (> 600 °C)")
    ax2.axvline(782.0, color="#8b0000", linestyle=":", linewidth=1.6, label="Fe–Zn Peritectic (782 °C)")

    ax2.plot(f850["Temp"], f850["MaxPrincipal"], color="#d62728", marker="o", markersize=3.5, label="850 °C Shoulder Path (Forming)")
    ax2.plot(f700["Temp"], f700["MaxPrincipal"], color="#1f77b4", marker="s", markersize=3.5, label="700 °C Shoulder Path (Forming)")

    # Mark bending peaks
    p850 = f850.loc[f850["MaxPrincipal"].idxmax()]
    p700 = f700.loc[f700["MaxPrincipal"].idxmax()]
    ax2.annotate(
        f"850 °C Peak: {p850['MaxPrincipal']:.0f} MPa\n@ {p850['Temp']:.0f} °C (LME Risk)",
        xy=(p850["Temp"], p850["MaxPrincipal"]), xytext=(655, 435),
        arrowprops=dict(arrowstyle="->", color="#d62728", lw=1.2),
        fontsize=8.5, color="#d62728", fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#d62728", alpha=0.95),
    )
    ax2.annotate(
        f"700 °C Peak: {p700['MaxPrincipal']:.0f} MPa\n@ {p700['Temp']:.0f} °C (LME-Free)",
        xy=(p700["Temp"], p700["MaxPrincipal"]), xytext=(495, 515),
        arrowprops=dict(arrowstyle="->", color="#1f77b4", lw=1.2),
        fontsize=8.5, color="#1f77b4", fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#1f77b4", alpha=0.95),
    )

    ax2.set_title("(b) LME Susceptibility Map at Die Shoulder (Forming)")
    ax2.set_xlabel("Shoulder Temperature (°C)")
    ax2.set_ylabel("Max. Principal Tensile Stress (MPa)")
    ax2.set_xlim(480, 870)
    ax2.set_ylim(0, 580)
    ax2.grid(True, linestyle="--", alpha=0.35)
    ax2.legend(loc="lower left", frameon=True, framealpha=0.95, fontsize=8.2)

    # Panel (c): Shoulder Stress & Plastic Strain (PEEQ) vs. Time
    ax3 = fig.add_subplot(gs[1, 0])
    ax3_r = ax3.twinx()

    l1 = ax3.plot(s700["Time"], s700["MaxPrincipal"], color="#1f77b4", label="700 °C Max. Principal (MPa)")
    l2 = ax3.plot(s850["Time"], s850["MaxPrincipal"], color="#d62728", label="850 °C Max. Principal (MPa)")
    l3 = ax3_r.plot(s700["Time"], s700["PEEQ"] * 100, color="#17becf", linestyle="--", label="700 °C PEEQ (%)")
    l4 = ax3_r.plot(s850["Time"], s850["PEEQ"] * 100, color="#ff7f0e", linestyle="--", label="850 °C PEEQ (%)")

    ax3.axvline(0.5, color="#666666", linestyle="--", linewidth=1.1, alpha=0.7)
    ax3.axvspan(0, 0.5, color="#f2f2f2", alpha=0.6)

    ax3.set_title("(c) Die Shoulder Stress & PEEQ Evolution (Node 3629)")
    ax3.set_xlabel("Total Time (s)")
    ax3.set_ylabel("Max. Principal Stress (MPa)")
    ax3_r.set_ylabel("Equivalent Plastic Strain, PEEQ (%)")
    ax3.set_xlim(0, 5.5)
    ax3.set_ylim(0, 540)
    ax3_r.set_ylim(0, 22)
    ax3.grid(True, linestyle="--", alpha=0.35)

    lines = l1 + l2 + l3 + l4
    ax3.legend(lines, [l.get_label() for l in lines], loc="upper right", frameon=True, framealpha=0.95, fontsize=8.2)

    # Panel (d): Explicit Quasi-Static Energy Balance Comparison
    ax4 = fig.add_subplot(gs[1, 1])
    ax4.plot(e700["Time"], e700["ALLIE_J"], color="#1f77b4", label="700 °C Internal Energy (ALLIE)")
    ax4.plot(e850["Time"], e850["ALLIE_J"], color="#d62728", label="850 °C Internal Energy (ALLIE)")
    ax4.plot(e700["Time"], e700["ALLKE_J"], color="#17becf", linestyle="--", label="700 °C Kinetic Energy (ALLKE)")
    ax4.plot(e850["Time"], e850["ALLKE_J"], color="#ff7f0e", linestyle="--", label="850 °C Kinetic Energy (ALLKE)")

    ax4.axvline(0.5, color="#666666", linestyle="--", linewidth=1.1, alpha=0.7)
    ax4.axvspan(0, 0.5, color="#f2f2f2", alpha=0.6)

    ax4.set_title("(d) Quasi-Static Energy Balance: 700 °C vs. 850 °C")
    ax4.set_xlabel("Total Time (s)")
    ax4.set_ylabel("Energy (J)")
    ax4.set_xlim(0, 5.5)
    ax4.set_ylim(-5, 155)
    ax4.grid(True, linestyle="--", alpha=0.35)
    ax4.legend(loc="center right", frameon=True, framealpha=0.95, fontsize=8.2)

    fig.suptitle(
        "20MnB8 U-Channel Hot Stamping: 700 °C (Low-Temp DHPF) vs. 850 °C (Conventional)",
        fontsize=13.5, fontweight="bold", y=0.97,
    )

    plt.savefig("Comparison_700C_vs_850C.png", dpi=300, bbox_inches="tight")
    print("Saved Comparison_700C_vs_850C.png successfully.")


if __name__ == "__main__":
    main()
