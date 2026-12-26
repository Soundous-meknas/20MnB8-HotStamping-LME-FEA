# 3D Coupled Thermal-Mechanical FEA of 20MnB8 U-Channel Hot Stamping (700 °C vs. 850 °C)

## 1. Project Overview
This is an independent computational metallurgy project where I modeled the 3D hot stamping (forming + die quenching) of a **20MnB8 press-hardened steel (PHS)** U-channel in **Abaqus/Explicit** and post-processed the results using **Python**.

The simulation is based on the study by **Khalatbari & McDermid (2026)** on mitigating **Liquid Metal Embrittlement (LME)** in Zn-coated PHS. The main goal is to compare two initial blank temperatures:
- **850 °C (Conventional Hot Stamping):** Above the Fe–Zn peritectic temperature (**782 °C**), where liquid Zn is present and can cause LME cracking under tensile stress.
- **700 °C (Low-Temperature Direct Hot Press Forming):** Below **782 °C**, aiming to avoid the LME window while still achieving fast enough die quenching for a full martensitic microstructure.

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

---

## 3. Key Results: 700 °C vs. 850 °C

| Parameter | 700 °C (Low-Temp) | 850 °C (Conventional) | Metallurgical Meaning |
| :--- | :---: | :---: | :--- |
| **Bottom Cooling Rate** (`600 → 200 °C`, Node 2221) | `309.4 °C/s` | `315.9 °C/s` | Both exceed the critical martensitic cooling rate (`> 30 °C/s`). |
| **Shoulder Cooling Rate** (`500 → 200 °C`, Node 3629) | `108.1 °C/s` | `116.9 °C/s` | Sufficiently fast cooling for martensite formation. |
| **Shoulder Temp. at Bending Peak** (`t = 0.35 s`) | `514.4 °C` | `620.7 °C` | `850 °C` stays `+106 °C` hotter during peak bending (LME risk). |
| **Shoulder Peak Tensile Stress** (`Max. Principal`) | `465.5 MPa` | `365.9 MPa` | Lower flow stress at `850 °C`, but high enough to open LME cracks with liquid Zn. |
| **Shoulder Max. Plastic Strain** (`PEEQ`) | `13.38%` | `17.42%` | Higher plastic strain at `850 °C` increases LME susceptibility. |
| **Energy Balance** (`Mean KE/IE` during Forming) | `3.79%` | `4.72%` | Both stay below `5%`, confirming quasi-static stability. |

### Spatial Distribution Along the U-Channel (`t = 0.5 s`)
Extracting data along the half cross-section path (`0 → 102 mm`, from Bottom Center `Node 2221` to Flange Edge `Node 4421`):
- **Max. Principal Stress Peak** occurs at the **Die Shoulder** (`s ≈ 72 mm`): `447.9 MPa` (`700 °C`) vs. `271.2 MPa` (`850 °C`).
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
├── plot_path_comparison_2.py      # Python script for cross-section path plots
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
   python plot_path_comparison_2.py
   ```

---

## 7. Notes & Limitations
- **Simplified Material & Coating:** The Zn coating layer and phase-transformation latent heat (austenite → martensite) were not explicitly modeled; LME risk is evaluated using the thermo-mechanical window (`T`, `Max. Principal`, and `PEEQ`) at the die shoulder.
- **Explicit Mass Scaling:** Mass scaling was tuned to keep computation time practical while keeping `Mean KE/IE < 5%` during forming.
- **Heavy Files Excluded:** `.odb` and `.cae` files are not uploaded due to GitHub file size limits, but all raw `.rpt` data and Python plotting scripts are included for full reproducibility.
