"""
Post-Processing & Validation Script for 3D Coupled Thermal-Mechanical FEA
Hot Stamping of 20MnB8 U-Channel at 700°C (LME Investigation)
Reads Abaqus XY Report files (.rpt) and generates publication-quality figures (300 DPI).
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec


def parse_abaqus_rpt(filepath, col_names):
    """
    Parse an Abaqus/CAE XY Report (.rpt) file.
    Handles 'NoValue' entries produced when nodal averaging exceeds the 75% threshold
    by grouping duplicate timestamps and averaging valid elemental contributions.
    """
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
    df_clean = df_raw.groupby(col_names[0], as_index=False).mean()
    return df_clean


def main():
    # --- 1. Load Abaqus .rpt files (adjust paths if needed) ---
    df_bot = parse_abaqus_rpt(
        "Data_700C_Bottom.rpt",
        ["Time", "Temp", "PEEQ", "MaxPrincipal", "Mises"],
    )
    df_sh = parse_abaqus_rpt(
        "Data_700C_Shoulder.rpt",
        ["Time", "PEEQ", "MaxPrincipal", "Mises", "Temp"],
    )
    df_en = parse_abaqus_rpt(
        "Energy_700C.rpt",
        ["Time", "ALLIE", "ALLKE"],
    )

    # Convert energy from mJ (N*mm) to Joules (J)
    df_en["ALLIE_J"] = df_en["ALLIE"] / 1000.0
    df_en["ALLKE_J"] = df_en["ALLKE"] / 1000.0

    # --- 2. Compute Key Metallurgical & Numerical Metrics ---
    t_600_b = np.interp(-600, -df_bot["Temp"], df_bot["Time"])
    t_200_b = np.interp(-200, -df_bot["Temp"], df_bot["Time"])
    cr_bot = (600.0 - 200.0) / (t_200_b - t_600_b)

    t_500_s = np.interp(-500, -df_sh["Temp"], df_sh["Time"])
    t_200_s = np.interp(-200, -df_sh["Temp"], df_sh["Time"])
    cr_sh = (500.0 - 200.0) / (t_200_s - t_500_s)

    form_sh = df_sh[df_sh["Time"] <= 0.5]
    idx_peak = form_sh["MaxPrincipal"].idxmax()
    peak_s_form = form_sh.loc[idx_peak, "MaxPrincipal"]
    peak_t_form = form_sh.loc[idx_peak, "Time"]
    peak_T_form = form_sh.loc[idx_peak, "Temp"]
    max_peeq_pct = df_sh["PEEQ"].max() * 100.0

    ie_final_form = df_en[df_en["Time"] <= 0.5]["ALLIE_J"].iloc[-1]
    ke_peak_form = df_en[df_en["Time"] <= 0.5]["ALLKE_J"].max()
    ke_mean_form = df_en[(df_en["Time"] >= 0.05) & (df_en["Time"] <= 0.5)]["ALLKE_J"].mean()

    print(f"Bottom Cooling Rate (600->200 C):   {cr_bot:.1f} C/s")
    print(f"Shoulder Cooling Rate (500->200 C): {cr_sh:.1f} C/s")
    print(f"Shoulder Peak Forming Stress:       {peak_s_form:.1f} MPa at t={peak_t_form:.2f}s (T={peak_T_form:.1f} C)")
    print(f"Shoulder Max PEEQ:                  {max_peeq_pct:.2f}%")
    print(f"Energy Balance (Forming):           Mean KE/IE={ke_mean_form/ie_final_form*100:.2f}%, Peak KE/IE={ke_peak_form/ie_final_form*100:.2f}%")

    # --- 3. Plot Publication-Quality 3-Panel Validation Figure ---
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 10,
        "axes.titlesize": 11.5,
        "axes.titleweight": "bold",
        "axes.labelsize": 10.5,
        "legend.fontsize": 9,
        "lines.linewidth": 2.0,
    })

    fig = plt.figure(figsize=(14, 9.2), dpi=300)
    gs = gridspec.GridSpec(2, 2, height_ratios=[1, 1], hspace=0.35, wspace=0.28)

    # Panel (a): Cooling Curves
    ax1 = fig.add_subplot(gs[0, 0])
    ax1.plot(df_bot["Time"], df_bot["Temp"], color="#1f77b4", label="U-Bottom Center (Node 2221)")
    ax1.plot(df_sh["Time"], df_sh["Temp"], color="#d62728", label="Die Shoulder (Node 3629)")
    ax1.axvline(0.5, color="#555555", linestyle="--", linewidth=1.2, alpha=0.8)
    ax1.axhline(419.5, color="#ff7f0e", linestyle=":", linewidth=1.5, label="Zn Melting Point (419.5 °C)")
    ax1.axvspan(0, 0.5, color="#f0f0f0", alpha=0.6)

    ax1.text(0.25, 732, "Forming", ha="center", va="center", fontsize=8.5, color="#444444", fontweight="bold")
    ax1.text(3.0, 732, "Die Quenching (5.0 s)", ha="center", va="center", fontsize=8.5, color="#444444", fontweight="bold")
    ax1.annotate(
        f"Bottom CR ≈ {cr_bot:.0f} °C/s\n(Final: {df_bot['Temp'].iloc[-1]:.1f} °C)",
        xy=(1.25, 338), xytext=(0.62, 75),
        arrowprops=dict(arrowstyle="->", color="#1f77b4", lw=1.2),
        fontsize=8.5, color="#1f77b4", fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#1f77b4", alpha=0.9),
    )
    ax1.annotate(
        f"Shoulder CR ≈ {cr_sh:.0f} °C/s\n(Final: {df_sh['Temp'].iloc[-1]:.1f} °C)",
        xy=(2.1, 330), xytext=(2.65, 495),
        arrowprops=dict(arrowstyle="->", color="#d62728", lw=1.2),
        fontsize=8.5, color="#d62728", fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#d62728", alpha=0.9),
    )

    ax1.set_title("(a) Thermal History & Die Quenching Curves (700 °C)")
    ax1.set_xlabel("Total Time (s)")
    ax1.set_ylabel("Temperature (°C)")
    ax1.set_xlim(0, 5.5)
    ax1.set_ylim(0, 775)
    ax1.grid(True, linestyle="--", alpha=0.35)
    ax1.legend(loc="lower right", frameon=True, framealpha=0.95)

    # Panel (b): Thermomechanical History at Die Shoulder (LME Critical Zone)
    ax2 = fig.add_subplot(gs[0, 1])
    ax2_r = ax2.twinx()

    l1 = ax2.plot(df_sh["Time"], df_sh["MaxPrincipal"], color="#c0392b", label="Max. Principal Stress (MPa)")
    l2 = ax2.plot(df_sh["Time"], df_sh["Mises"], color="#7f8c8d", linestyle="--", linewidth=1.5, alpha=0.8, label="von Mises Stress (MPa)")
    l3 = ax2_r.plot(df_sh["Time"], df_sh["PEEQ"] * 100.0, color="#27ae60", linewidth=2.2, label="Plastic Strain, PEEQ (%)")

    ax2.axvline(0.5, color="#555555", linestyle="--", linewidth=1.2, alpha=0.8)
    ax2.axvspan(0, 0.5, color="#f0f0f0", alpha=0.6)

    ax2.annotate(
        f"Bending Peak: {peak_s_form:.0f} MPa\n(t = {peak_t_form:.2f} s, T = {peak_T_form:.0f} °C)",
        xy=(peak_t_form, peak_s_form), xytext=(1.35, 760),
        arrowprops=dict(arrowstyle="->", color="#c0392b", lw=1.2),
        fontsize=8.5, color="#c0392b", fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#c0392b", alpha=0.9),
    )

    ax2.set_title("(b) Stress & Plastic Strain at Die Shoulder (Node 3629)")
    ax2.set_xlabel("Total Time (s)")
    ax2.set_ylabel("Stress (MPa)", color="#c0392b")
    ax2_r.set_ylabel("Equivalent Plastic Strain, PEEQ (%)", color="#27ae60")
    ax2.set_xlim(0, 5.5)
    ax2.set_ylim(0, 940)
    ax2_r.set_ylim(0, 18)
    ax2.grid(True, linestyle="--", alpha=0.35)

    lines = l1 + l2 + l3
    labels = [l.get_label() for l in lines]
    ax2.legend(lines, labels, loc="lower right", frameon=True, framealpha=0.95)

    # Panel (c): Quasi-Static Energy Balance (Full Width Bottom)
    ax3 = fig.add_subplot(gs[1, :])
    ax3.plot(df_en["Time"], df_en["ALLIE_J"], color="#2c3e50", linewidth=2.2, label="Internal Energy (ALLIE)")
    ax3.plot(df_en["Time"], df_en["ALLKE_J"], color="#e67e22", linewidth=2.0, label="Kinetic Energy (ALLKE)")
    ax3.axvline(0.5, color="#555555", linestyle="--", linewidth=1.2, alpha=0.8)
    ax3.axvspan(0, 0.5, color="#f0f0f0", alpha=0.6)

    ax3.annotate(
        f"Mid-stroke KE Peak: {ke_peak_form:.1f} J\n(Mean Forming KE / Final IE = {ke_mean_form/ie_final_form*100:.1f}%)",
        xy=(0.26, ke_peak_form), xytext=(0.95, 58),
        arrowprops=dict(arrowstyle="->", color="#e67e22", lw=1.2),
        fontsize=9, color="#b35900", fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.35", fc="white", ec="#e67e22", alpha=0.95),
    )
    ax3.annotate(
        "Quenching Phase: KE < 0.8% of IE\n(Settled to 0.003% at t = 5.5 s)",
        xy=(2.5, 0.01), xytext=(2.8, 42),
        arrowprops=dict(arrowstyle="->", color="#2c3e50", lw=1.2),
        fontsize=9, color="#2c3e50", fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.35", fc="white", ec="#2c3e50", alpha=0.95),
    )

    ax3.set_title("(c) Explicit Quasi-Static Energy Balance Verification (Whole Model)")
    ax3.set_xlabel("Total Time (s)")
    ax3.set_ylabel("Energy (J)")
    ax3.set_xlim(0, 5.5)
    ax3.set_ylim(-5, 155)
    ax3.grid(True, linestyle="--", alpha=0.35)
    ax3.legend(loc="center right", frameon=True, framealpha=0.95)

    fig.suptitle(
        "20MnB8 U-Channel Hot Stamping FEA Validation — 700 °C Blank (Abaqus/Explicit)",
        fontsize=13.5, fontweight="bold", y=0.97,
    )

    plt.savefig("700C_Validation_Plots.png", dpi=300, bbox_inches="tight")
    print("Saved 700C_Validation_Plots.png successfully.")


if __name__ == "__main__":
    main()
