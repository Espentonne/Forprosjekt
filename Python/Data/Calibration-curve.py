import numpy as np
import matplotlib.pyplot as plt
from scipy.interpolate import PchipInterpolator

# --- CNC calibration points ---
# vertical height in mm
height_coarse = np.array([1,2,3,4,5,6,7,8,9,10], dtype=float)
adc_coarse = np.array([274, 595.3, 900.9, 1225.7, 1554.3, 1882.6, 2214.5, 2533.2, 2848.3, 3217.8], dtype=float)

# Merge coarse + fine
height_all = np.concatenate([height_coarse])
adc_all = np.concatenate([adc_coarse])

# Sort by ADC to ensure monotonic increasing order
sort_idx = np.argsort(adc_all)
adc_all = adc_all[sort_idx]
height_all = height_all[sort_idx]

# --- Fit monotonic cubic PCHIP interpolator ---
adc_to_mm = PchipInterpolator(adc_all, height_all)

# --- Example: convert measured ADC to mm ---
adc_test = np.linspace(adc_all.min(), adc_all.max(), 400)
height_smooth = adc_to_mm(adc_test)

# --- Plot calibration curve ---
plt.figure(figsize=(8,5))
plt.plot(adc_test, height_smooth, label="Calibration curve (PCHIP)")
plt.scatter(adc_all, height_all, color='red', label="CNC calibration points")
plt.xlabel("ADC")
plt.ylabel("Vertical height (mm)")
plt.title("Potentiometer ADC → Vertical Height Calibration")
plt.legend()
plt.grid(True)
plt.show()