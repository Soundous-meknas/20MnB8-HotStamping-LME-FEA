# 3D Coupled Thermal-Mechanical FEA of 20MnB8 U-Channel Hot Stamping (700 °C vs. 850 °C)

## 1. Project Overview
This is an independent computational metallurgy project where I modeled the 3D hot stamping (forming + die quenching) of a **20MnB8 press-hardened steel (PHS)** U-channel in **Abaqus/Explicit** and post-processed the results using **Python**.
> **Scope Note:** This model does not directly simulate LME crack initiation or propagation. Instead, it provides a numerical assessment of the local thermo-mechanical conditions (`T`, maximum principal tensile stress, and `PEEQ`) associated with LME susceptibility during hot stamping.

The simulation is based on the study by **Khalatbari & McDermid (2026)** on mitigating **Liquid Metal Embrittlement (LME)** in Zn-coated PHS. The main goal is to compare two initial blank temperatures:
- **850 °C (Conventional Hot Stamping):** Above the `782 °C` Fe–Zn peritectic reference temperature, where—depending on coating composition and Fe–Zn intermetallic evolution—liquid Zn phases can be present and increase LME susceptibility under tensile stress.
- **700 °C (Low-Temperature Direct Hot Press Forming):** Below the `782 °C` Fe–Zn reference threshold examined in the reference study, aiming to reduce the thermo-mechanical window associated with LME while maintaining rapid die quenching.

---

## Simulation Animations (700 °C Hot Stamping)

| Full Assembly (Front View) | 20MnB8 Blank Only (3D View) |
| :---: | :---: |
| ![All Parts Forming](Forming_AllParts_Front.gif) | ![Blank 3D](Blank_3D_700C.gif) |

---

## 2. Model Setup (Abaqus/Explicit)
- **Units:** `mm, N, MPa, s, °C`
- **Blank:** 20MnB8 steel, `1.2 mm` thickness (3D deformable solid, coupled temp-displacement).
- **Tools (Rigid):**
  - **Die:** `26.35 mm` cavity, shoulder radius `R = 5 mm`, bottom radius `R = 6 mm`.
  - **Punch:** `50 mm` width, corner radius `R = 5 mm`.
  - **Blank Holder:** Constant Blank Holder Force `BHF = 3000 N`.
- **Process Steps (Total = `5.5 s`):**
  1. **Forming (`0.0 → 0.5 s`):** Punch draws the blank into the die cavity.
  2. **Die Quenching (`0.5 → 5.5 s`):** Closed-die holding for `5.0 s` to extract heat rapidly.
### Summary of Input Parameters & Sources

| Parameter | Value & Unit | Source | Steel Grade | Reason for Use | Basis (Measured vs. Literature) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Blank Thickness** | `1.2 mm` | Khalatbari & McDermid (2026) | 20MnB8 (PHS) | Match reference sheet gauge | From reference study |
| **Initial Blank Temperatures** | `700 °C` vs. `850 °C` | Khalatbari & McDermid (2026) | 20MnB8 (PHS) | Compare low-temp DHPF (below `782 °C`) vs. conventional hot stamping | From reference study |
| **U-Channel Tool Geometry** | Die: `26.35 mm` cavity, `R = 5 / 6 mm`; Punch: `50 mm`, `R = 5 mm` | Reference / Standard U-channel setup | 20MnB8 (PHS) | Reproduce industrial bending–unbending and die-shoulder contact | From reference / standard setup |
| **Blank Holder Force (BHF)** | `3000 N` (constant) | Standard hot-stamping FEA practice | 22MnB5 / 20MnB8 | Prevent flange wrinkling and control draw-in | Assumed from literature |
| **Process Time Steps** | Forming: `0.5 s`; Quenching: `5.0 s` | Standard hot-stamping cycle | 22MnB5 / 20MnB8 | Capture forming deformation followed by closed-die quenching | Assumed from literature |
| **Temp.-Dependent Flow Stress & E(T)** | Tabular data (`20–850 °C`) | Standard PHS literature | 22MnB5 / 20MnB8 | Capture thermal softening during high-temperature forming | Assumed from literature (not lab-calibrated) |
| **Thermal Properties (k, cp, ρ)** | Standard PHS values | Standard PHS literature | 22MnB5 / 20MnB8 | Model transient heat transfer and die cooling rates | Assumed from literature |
| **Friction Coefficient (μ)** | `0.15` (Penalty, isotropic) | Standard hot-stamping literature | 22MnB5 / 20MnB8 | Represent tool–blank interfacial friction during drawing | Assumed from literature (not calibrated for Zn coating) |
| **Thermal Contact Conductance (h)** | `3000 W/(m²·K)` (`3 mW/(mm²·°C)` at `0 mm` clearance; tabular drop to `0` at `0.3 mm`) | Standard hot-stamping literature | 22MnB5 / 20MnB8 | Control heat extraction from hot blank to cold dies | Assumed from literature (not experimentally calibrated) |
| **Reference Martensitic Cooling Rate** | `~27–30 °C/s` (used as `> 30 °C/s` benchmark) | Typical boron-steel PHS literature (e.g., 22MnB5 / 20MnB8) | 22MnB5 / 20MnB8 | Indicative benchmark for martensitic hardenability (varies with exact chemistry and austenitization route) | Literature benchmark |

---

## 3. Key Results: 700 °C vs. 850 °C

| Parameter | 700 °C (Low-Temp) | 850 °C (Conventional) | Metallurgical Meaning |
| :--- | :---: | :---: | :--- |
| **Bottom Cooling Rate** (`600 → 200 °C`, Node 2221) | `309.4 °C/s` | `315.9 °C/s` | Well above the typical `~30 °C/s` PHS martensitic cooling benchmark. |
| **Shoulder Cooling Rate** (`500 → 200 °C`, Node 3629) | `108.1 °C/s` | `116.9 °C/s` | Sufficiently fast cooling for martensite formation. |
| **Shoulder Temp. at Bending Peak** (`t = 0.35 s`) | `514.4 °C` | `620.7 °C` | `850 °C` remains `+106 °C` hotter during peak bending (note: actual LME requires spatiotemporal overlap of liquid Zn and tensile stress). |
| **Shoulder Peak Tensile Stress** (History max, Node 3629) | `465.5 MPa` | `365.9 MPa` | Peak over the forming history; lower flow stress at `850 °C`, but significant tension persists at elevated temperature. |
| **Shoulder Max. Plastic Strain** (`PEEQ`) | `13.38%` | `17.42%` | Higher plastic strain at `850 °C` increases LME susceptibility. |
| **Energy Balance** (`Mean KE/IE` during Forming) | `3.79%` | `4.72%` | Both stay below `5%`, indicating an acceptable quasi-static energy ratio (full mass-scaling sensitivity noted in Future Work). |

### Spatial Distribution Along the U-Channel (`t = 0.5 s`)
Extracting data along the half cross-section path (`0 → 102 mm`, from Bottom Center `Node 2221` to Flange Edge `Node 4421`):
- **Max. Principal Stress Peak (at `t = 0.5 s` snapshot)** occurs at the **Die Shoulder** (`s ≈ 72 mm`): `447.9 MPa` (`700 °C`) vs. `271.2 MPa` (`850 °C`). *(Lower than the history peaks in the table above because this path is extracted at the end of forming rather than at the peak-bending instant.)*
- **PEEQ Peak** occurs at the **Lower Sidewall / Punch Radius Exit** (`s ≈ 32 mm`) due to bending–unbending: `25.22%` (`700 °C`) vs. `25.57%` (`850 °C`).

---

## 4. Validation & Comparison Plots

### (1) Thermal History, LME Window & Energy Balance (`700 °C` vs. `850 °C`)
![Comparison 700C vs 850C](Comparison_700C_vs_850C.png)

### (2) Cross-Sectional Stress & Plastic Strain Profiles (`Path Plot`)
![Path Comparison](Path_Comparison_700C_vs_850C.png)

### (3) Individual `700 °C` Validation Summary
![700C Validation](700C_Validation_Plots.png)

---

## 5. Repository Structure
```text
├── Data_700C_Bottom.rpt           # Abaqus nodal history (Node 2221, 700 °C)
├── Data_700C_Shoulder.rpt         # Abaqus nodal history (Node 3629, 700 °C)
├── Energy_700C.rpt                # Whole-model ALLIE & ALLKE (700 °C)
├── Data_850C_Bottom.rpt           # Abaqus nodal history (Node 2221, 850 °C)
├── Data_850C_Shoulder.rpt         # Abaqus nodal history (Node 3629, 850 °C)
├── Energy_850C.rpt                # Whole-model ALLIE & ALLKE (850 °C)
├── Path_700C.rpt                  # Cross-section path data at t = 0.5 s (700 °C)
├── Path_850C.rpt                  # Cross-section path data at t = 0.5 s (850 °C)
├── plot_700C_results.py           # Python script for 700 °C validation plots
├── compare_700C_vs_850C.py        # Python script for 700 °C vs. 850 °C comparison
├── plot_path_comparison.py      # Python script for cross-section path plots
├── 700C_Validation_Plots.png      # Output figure (300 DPI)
├── Comparison_700C_vs_850C.png    # Output figure (300 DPI)
├── Path_Comparison_700C_vs_850C.png # Output figure (300 DPI)
└── README.md
```

---

## 6. How to Run the Python Scripts
1. Install the required libraries:
   ```bash
   pip install numpy pandas matplotlib
   ```
2. Run any script from the project folder:
   ```bash
   python compare_700C_vs_850C.py
   python plot_path_comparison.py
   ```

---

## 7. Notes, Limitations & Future Work
- **Source of Input Parameters:** The U-channel geometry, blank thickness (`1.2 mm`), and initial blank temperatures (`700 °C` vs. `850 °C`) are based on Khalatbari & McDermid (2026). Temperature-dependent material properties for 20MnB8 steel, along with friction and thermal contact conductance parameters, are taken from standard press-hardening literature rather than experimentally calibrated for a specific coating–die pair.
- **No Direct Experimental Validation:** This is a comparative parametric FEA study (`700 °C` vs. `850 °C`) aimed at capturing relative thermo-mechanical trends rather than exact experimental stress/temperature values.
- **Coating & LME Representation:** The Zn coating layer, Fe–Zn interfacial reactions, and phase-transformation latent heat (austenite → martensite) were not explicitly modeled; LME susceptibility is assessed indirectly using the shoulder thermo-mechanical window (`T`, `Max. Principal`, and `PEEQ`).
- **Sensitivity Analysis (Future Work):** While explicit mass scaling was verified via the global energy balance (`Mean KE/IE < 5%`), a systematic sensitivity study on mesh density, friction coefficient, and mass-scaling factor is planned as future work.
- **Heavy Files Excluded:** `.odb` and `.cae` files are excluded due to GitHub file size limits, while all raw `.rpt` data and Python plotting scripts are included for reproducibility.
