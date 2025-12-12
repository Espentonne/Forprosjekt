import serial
import time
import csv
import numpy as np
import os
import threading

# === CONFIGURATION ===
PORT = "/dev/cu.usbserial-A5069RR4"  # Adjust to your serial port
BAUD = 115200
NUM_POSITIONS = 10           # Number of positions along the sample
SAMPLES_PER_POSITION = 10    # Number of readings per position

# === SERIAL CONNECTION ===
ser = serial.Serial(PORT, BAUD, timeout=0.1)
time.sleep(2)  # Allow microcontroller to reset

print("\n=== STRAIN GAUGE MANUAL REPEATABILITY TEST ===")
print(f"{NUM_POSITIONS} positions, {SAMPLES_PER_POSITION} samples each.\n")

latest_value = None
running = True

# --- Serial reading thread ---
def read_serial_continuous():
    global latest_value, running
    while running:
        if ser.in_waiting > 0:
            lines = ser.read(ser.in_waiting).decode('utf-8', errors='ignore').splitlines()
            for line in lines:
                if line.startswith("SG:"):
                    try:
                        latest_value = int(line.split(":")[1])
                    except:
                        pass
        time.sleep(0.001)

thread = threading.Thread(target=read_serial_continuous, daemon=True)
thread.start()

def get_next_filename(base="strain_test", ext=".csv"):
    i = 1
    while os.path.exists(f"{base}_{i}{ext}"):
        i += 1
    return f"{base}_{i}{ext}"

# === MAIN MEASUREMENT LOOP ===
results = []
all_values = []

for pos in range(NUM_POSITIONS):
    input(f"Position sample for measurement {pos+1}/{NUM_POSITIONS} and press ENTER...")

    samples = []
    while len(samples) < SAMPLES_PER_POSITION:
        if latest_value is not None:
            samples.append(latest_value)
            all_values.append(latest_value)
            print(f"  Sample {len(samples)}/{SAMPLES_PER_POSITION}: {latest_value}", end="\r")
            time.sleep(0.01)

    mean_val = np.mean(samples)
    std_val = np.std(samples)
    results.append((pos+1, mean_val, std_val))
    print(f"\nCaptured Measurement {pos+1}: Mean={mean_val:.2f}, Std={std_val:.2f}")

# Stop serial thread
running = False
time.sleep(0.1)
ser.close()

# --- Compute overall statistics ---
overall_mean = np.mean(all_values)
overall_std = np.std(all_values)
print(f"\nOverall statistics across all {NUM_POSITIONS*SAMPLES_PER_POSITION} measurements:")
print(f"  Mean: {overall_mean:.2f}, Std Dev: {overall_std:.2f}")

# --- SAVE CSV ---
filename = get_next_filename()
with open(filename, "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["Measurement", "Mean_SG", "Std_SG"])
    for row in results:
        writer.writerow(row)
    writer.writerow(["Overall", overall_mean, overall_std])

print(f"\nSaved results to: {filename}")
