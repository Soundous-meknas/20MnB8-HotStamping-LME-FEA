"""
Cross-Sectional Path Comparison (Figures 10 & 12 Validation)
20MnB8 U-Channel Hot Stamping: 700 °C vs. 850 °C (End of Forming, t = 0.5 s)
Plots Max. Principal Tensile Stress and Equivalent Plastic Strain (PEEQ) along
the true distance from U-Bottom Center (Node 2221) to Flange Edge (Node 4421).
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec


def parse_path_rpt(filepath, col_names):
    rows = []
    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            parts = line.strip().split()
            if len(parts) != len(col_names):
                continue
            try:
                vals = [float(p) for p in parts]
                rows.append(vals)
            except ValueError:
                continue
    return pd.DataFrame(rows, columns=col_names)


def main():
    p700 = parse_path_rpt("Path_700C.rpt", ["Dist", "MaxP", "PEEQ"])
    p850 = parse_path_rpt("Path_850C.rpt", ["Dist", "MaxP", "PEEQ"])

    # Convert PEEQ to %
    p700["PEEQ_pct"] = p700["PEEQ"] * 100.0
    p850["PEEQ_pct"] = p850["PEEQ"] * 100.0

    # Print key spatial metrics
    for name, df in [("700 C", p700), ("850 C", p850)]:
        i_s = df["MaxP"].idxmax()
        i_p = df["PEEQ_pct"].idxmax()
        print(f"=== {name} Path Summary (End of Forming, t = 0.5 s) ===")
        print(f"  Total Path Length:     {df['Dist'].iloc[-1]:.2f} mm ({len(df)} nodes)")
        print(f"  Peak Max. Principal:   {df.loc[i_s, 'MaxP']:.1f} MPa at s = {df.loc[i_s, 'Dist']:.1f} mm (Die Shoulder)")
        print(f"  Peak PEEQ:             {df.loc[i_p, 'PEEQ_pct']:.2f}% at s = {df.loc[i_p, 'Dist']:.1f} mm (Lower Sidewall / Punch Radius Exit)")

    # --- Plot 2-Panel Publication-Quality Path Comparison ---
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 10,
        "axes.titlesize": 11.5,
        "axes.titleweight": "bold",
        "axes.labelsize": 10.5,
        "legend.fontsize": 9.2,
        "lines.linewidth": 2.1,
    })

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12.5, 8.8), dpi=300, sharex=True)
    plt.subplots_adjust(hspace=0.18)

    # Geometric zones along the U-channel half cross-section (mm)
    zones = [
        (0, 20, "#f4f6f7", "U-Bottom"),
        (20, 30, "#ebf5fb", "Punch\nCorner"),
        (30, 62, "#f9f9f9", "Sidewall"),
        (62, 74, "#fdedec", "Die\nShoulder"),
        (74, 104, "#f4f6f7", "Flange"),
    ]

    for ax in (ax1, ax2):
        for x0, x1, col, _ in zones:
            ax.axvspan(x0, x1, color=col, alpha=0.85, zorder=0)
        for x_b in (20, 30, 62, 74):
            ax.axvline(x_b, color="#bbbbbb", linestyle="--", linewidth=0.9, zorder=1)
        ax.grid(True, linestyle=":", alpha=0.45, zorder=1)

    # Panel (a): Max. Principal Tensile Stress
    ax1.plot(p700["Dist"], p700["MaxP"], color="#1f77b4", marker="s", markersize=3.8, label="700 °C — Low-Temp DHPF (LME-Free)")
    ax1.plot(p850["Dist"], p850["MaxP"], color="#d62728", marker="o", markersize=3.8, label="850 °C — Conventional (LME Risk)")
    ax1.axhline(0, color="#444444", linewidth=0.9, alpha=0.7)

    # Annotate Die Shoulder peaks
    i700_s = p700["MaxP"].idxmax()
    i850_s = p850["MaxP"].idxmax()
    ax1.annotate(
        f"700 °C Peak: {p700.loc[i700_s, 'MaxP']:.0f} MPa\n(s = {p700.loc[i700_s, 'Dist']:.1f} mm)",
        xy=(p700.loc[i700_s, "Dist"], p700.loc[i700_s, "MaxP"]),
        xytext=(77.5, 410),
        arrowprops=dict(arrowstyle="->", color="#1f77b4", lw=1.2),
        fontsize=8.8, color="#1f77b4", fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#1f77b4", alpha=0.95),
    )
    ax1.annotate(
        f"850 °C Peak: {p850.loc[i850_s, 'MaxP']:.0f} MPa\n(s = {p850.loc[i850_s, 'Dist']:.1f} mm)",
        xy=(p850.loc[i850_s, "Dist"], p850.loc[i850_s, "MaxP"]),
        xytext=(77.5, 275),
        arrowprops=dict(arrowstyle="->", color="#d62728", lw=1.2),
        fontsize=8.8, color="#d62728", fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#d62728", alpha=0.95),
    )

    # Zone headers at top of Panel (a)
    for x0, x1, _, lbl in zones:
        ax1.text((x0 + x1) / 2.0, 488, lbl, ha="center", va="top", fontsize=8.5, fontweight="bold", color="#333333")

    ax1.set_title("(a) Maximum Principal Stress Distribution Along U-Channel Cross-Section (t = 0.5 s)")
    ax1.set_ylabel("Max. Principal Stress (MPa)")
    ax1.set_ylim(-80, 515)
    ax1.legend(loc="lower left", frameon=True, framealpha=0.95)

    # Panel (b): Equivalent Plastic Strain (PEEQ %)
    ax2.plot(p700["Dist"], p700["PEEQ_pct"], color="#1f77b4", marker="s", markersize=3.8, label="700 °C — PEEQ (%)")
    ax2.plot(p850["Dist"], p850["PEEQ_pct"], color="#d62728", marker="o", markersize=3.8, label="850 °C — PEEQ (%)")

    i850_p = p850["PEEQ_pct"].idxmax()
    ax2.annotate(
        f"Sidewall Bending–Unbending Plateau\nMax PEEQ ≈ {p850.loc[i850_p, 'PEEQ_pct']:.1f}% (850 °C) vs. {p700['PEEQ_pct'].max():.1f}% (700 °C)",
        xy=(p850.loc[i850_p, "Dist"], p850.loc[i850_p, "PEEQ_pct"]),
        xytext=(40.0, 27.2),
        arrowprops=dict(arrowstyle="->", color="#333333", lw=1.2),
        fontsize=8.8, color="#222222", fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#555555", alpha=0.95),
    )

    ax2.set_title("(b) Equivalent Plastic Strain (PEEQ) Distribution Along U-Channel Cross-Section (t = 0.5 s)")
    ax2.set_xlabel("True Distance Along Half U-Channel Cross-Section, s (mm)  [0 mm = Bottom Center → 102 mm = Flange Edge]")
    ax2.set_ylabel("Equivalent Plastic Strain, PEEQ (%)")
    ax2.set_xlim(0, 103.5)
    ax2.set_ylim(-1.5, 31.5)
    ax2.legend(loc="upper right", frameon=True, framealpha=0.95)

    fig.suptitle(
        "Spatial Stress & Plastic Strain Profiles (700 °C vs. 850 °C) — U-Channel Hot Stamping",
        fontsize=13.5, fontweight="bold", y=0.96,
    )

    plt.savefig("Path_Comparison_700C_vs_850C.png", dpi=300, bbox_inches="tight")
    print("Saved Path_Comparison_700C_vs_850C.png successfully.")


if __name__ == "__main__":
    main()
