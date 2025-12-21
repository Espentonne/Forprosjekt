import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.interpolate import interp1d


x_step = 3.0  # Horizontal axis tick spacing (mm)
y_step = 1.0  # Vertical axis tick spacing (mm)


df_pot = pd.read_excel(r"C:\Users\sondr\Downloads\pot_test_1.xlsx")
measurement_pot = df_pot["Measurement"].to_numpy()   # horizontal mm
mean_adc = df_pot["Mean_ADC"].to_numpy()
std_adc = df_pot["Std_ADC"].to_numpy()
n = 10
sem = std_adc / np.sqrt(n)

# CNC calibration: ADC → mm
height_coarse = np.array([1,2,3,4,5,6,7,8,9,10], dtype=float)
adc_coarse = np.array([274, 595.3, 900.9, 1225.7, 1554.3,
                       1882.6, 2214.5, 2533.2, 2848.3, 3217.8], dtype=float)
adc_to_mm = interp1d(adc_coarse, height_coarse,
                     kind='linear', fill_value="extrapolate")
height_pot_mm = adc_to_mm(mean_adc)


df_laser = pd.read_excel(r"C:\Users\sondr\Downloads\Laser_calibration_data.xlsx")
measurement_laser = df_laser["Horisontal_mm"].to_numpy()
laser_height_raw = df_laser["height values measured"].to_numpy()

# Clean and convert laser heights to float
laser_height = []
for x in laser_height_raw:
    if pd.isna(x):
        laser_height.append(np.nan)
    else:
        x_str = str(x).strip().replace(',', '.')
        try:
            laser_height.append(float(x_str))
        except ValueError:
            laser_height.append(np.nan)
laser_height = np.array(laser_height, dtype=float)



df_true = pd.read_excel(r"C:\Users\sondr\OneDrive - NTNU\SkoleDokumenter\PROSJEKTOPPGAVE\mylittleshit\Ground_truth_spline.xlsx")

x_true = df_true["X_True"].to_numpy(dtype=float)
y_true = df_true["Y_True"].to_numpy(dtype=float)


sort_idx = np.argsort(x_true)
x_true = x_true[sort_idx]
y_true = y_true[sort_idx]

# Remove NaNs
valid_idx = ~np.isnan(laser_height)
measurement_laser = measurement_laser[valid_idx]
laser_height = laser_height[valid_idx]

# Sort by horizontal position
sort_idx = np.argsort(measurement_laser)
measurement_laser = measurement_laser[sort_idx]
laser_height = laser_height[sort_idx]

# Calibrate laser to known min/max heights (0 → 0 mm, max → 7.6 mm)
true_min = 0.0
true_max = 7.6268
laser_min = np.min(laser_height)
laser_max = np.max(laser_height)
calibrated_laser_height = (laser_height - laser_min) / (laser_max - laser_min) * (true_max - true_min) + true_min


fig, ax = plt.subplots(figsize=(10,6), dpi=80)

# Potentiometer curve (blue)
ax.plot(measurement_pot, height_pot_mm, 'o-', color='blue', linewidth=2, markersize=5, label="Potentiometer")

# Calibrated laser curve (red)
ax.plot(measurement_laser, calibrated_laser_height, 's-', color='red', linewidth=2, markersize=5, label="Laser (calibrated)")

# True curve (green)
ax.plot(x_true, y_true, color='green', linewidth=1.5, markersize=5, label="True (X_True / Y_True)")


# Equal axis scaling
ax.set_aspect(aspect='equal', adjustable='box')

# Grid
ax.grid(True)

# Custom tick steps
ax.set_xticks(np.arange(int(min(min(measurement_pot), min(measurement_laser))),
                        int(max(max(measurement_pot), max(measurement_laser)))+1, x_step))
ax.set_yticks(np.arange(true_min, true_max+y_step, y_step))

# Labels, title, legend
ax.set_xlabel("Horizontal Position (mm)")
ax.set_ylabel("Vertical Height (mm)")
ax.set_title("Overlay: Potentiometer vs Calibrated Laser Height")
ax.legend()
plt.tight_layout()
plt.show()
