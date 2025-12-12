import cv2
import numpy as np
import csv
import os

# === Camera setup ===
cap = cv2.VideoCapture(0)
if not cap.isOpened():
    raise RuntimeError("Camera not found!")

# === Region of interest (ROI) ===
x1, y1 = 910, 165
x2, y2 = 930, 290
roi_height_px = y2 - y1
mm_range_y = 7.0  # vertical span in mm

# === Scan configuration ===
NUM_POSITIONS = 70
SAMPLES_PER_POSITION = 10
OUTPUT_DIR = "laser_scans"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Global flag to start measurement on mouse click
start_measurement = False
def on_mouse(event, x, y, flags, param):
    global start_measurement
    if event == cv2.EVENT_LBUTTONDOWN:
        start_measurement = True

cv2.namedWindow("Camera")
cv2.setMouseCallback("Camera", on_mouse)

# === Helper functions ===
def get_next_filename(base="laser_scan", ext=".csv"):
    i = 1
    while os.path.exists(os.path.join(OUTPUT_DIR, f"{base}_{i}{ext}")):
        i += 1
    return os.path.join(OUTPUT_DIR, f"{base}_{i}{ext}")

def compute_height_mm(frame):
    roi = frame[y1:y2, x1:x2]
    hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)

    # Broad HSV range for pink/magenta laser; tune as needed
    lower_pink = np.array([120, 50, 50])
    upper_pink = np.array([170, 255, 255])

    mask = cv2.inRange(hsv, lower_pink, upper_pink)

    ys = []
    for x in range(0, mask.shape[1], 2):
        column = mask[:, x]
        y_indices = np.where(column > 0)[0]
        if len(y_indices) > 0:
            ys.append(np.mean(y_indices))

    if not ys:
        return None, mask

    avg_y_px = np.mean(ys)
    height_mm = (avg_y_px / roi_height_px) * mm_range_y
    return height_mm, mask

# === Main scanning loop ===
all_values = []
results = []

try:
    for pos in range(NUM_POSITIONS):
        print(f"\nPosition {pos+1}/{NUM_POSITIONS}: place sample and click in Camera window to start...")

        # Wait for mouse click to start
        start_measurement = False
        while not start_measurement:
            ret, frame = cap.read()
            if not ret:
                continue

            cv2.rectangle(frame, (x1, y1), (x2, y2), (0,0,255), 2)
            cv2.putText(frame, "Click in window to start, ESC to abort",
                        (20,40), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0,255,0), 2)
            cv2.imshow("Camera", frame)

            if cv2.waitKey(1) & 0xFF == 27:  # ESC to abort
                raise KeyboardInterrupt

        # Capture samples for this position
        samples = []
        while len(samples) < SAMPLES_PER_POSITION:
            ret, frame = cap.read()
            if not ret:
                continue

            height_mm, mask = compute_height_mm(frame)

            # Highlight detected laser in green
            frame_roi = frame[y1:y2, x1:x2].copy()
            frame_roi[mask > 0] = [0, 255, 0]
            frame[y1:y2, x1:x2] = frame_roi

            if height_mm is not None:
                samples.append(height_mm)
                print(f"  Sample {len(samples)}/{SAMPLES_PER_POSITION}: {height_mm:.3f} mm", end="\r")
                cv2.putText(frame, f"H: {height_mm:.3f} mm",
                            (20,70), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0,255,0), 2)
            else:
                cv2.putText(frame, "Laser not detected", (20,70),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0,0,255), 2)

            cv2.imshow("Camera", frame)
            cv2.imshow("Laser Mask (ROI)", mask)

            if cv2.waitKey(1) & 0xFF == 27:
                raise KeyboardInterrupt

        mean_mm = np.mean(samples)
        std_mm = np.std(samples)
        results.append((pos+1, mean_mm, std_mm))
        all_values.extend(samples)
        print(f"\nCaptured Position {pos+1}: Mean={mean_mm:.3f} mm, Std={std_mm:.3f} mm")

    # Overall statistics
    overall_mean = np.mean(all_values)
    overall_std = np.std(all_values)
    print(f"\nOverall statistics across all {NUM_POSITIONS*SAMPLES_PER_POSITION} measurements:")
    print(f"  Mean: {overall_mean:.3f} mm, Std Dev: {overall_std:.3f} mm")

    # Save CSV
    filename = get_next_filename()
    with open(filename, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Position", "Mean_mm", "Std_mm"])
        for row in results:
            writer.writerow(row)
        writer.writerow(["Overall", overall_mean, overall_std])

    print(f"\n✅ Scan complete. Data saved to {filename}")

except KeyboardInterrupt:
    print("\nScan aborted by user.")

finally:
    cap.release()
    cv2.destroyAllWindows()
