import os
import sys
import time
import traceback
from picamera2 import Picamera2


if len(sys.argv) != 3:
    print("\tusage: python timelapse.py <output_folder> <timelapse_interval_seconds>")
    exit()

output_folder = sys.argv[1]
timelapse_interval_seconds = float(sys.argv[2])

# Initialize camera
try:
    picam2 = Picamera2()
    picam2.configure(picam2.create_still_configuration())
    picam2.start()
except Exception as e:
    print("Camera initialization failed:", e)
    traceback.print_exc()
    exit()


# Capture loop
counter = 0
while True:
    try:
        filename = os.path.join(output_folder, f"{counter:08d}.jpg")
        if picam2:
            picam2.capture_file(filename)
            print(f"Captured {filename}")
        else:
            print("Camera not available — skipping capture.")
        counter += 1
        time.sleep(timelapse_interval_seconds)
    except Exception as e:
        print("Error during capture:", e)
        traceback.print_exc()
        break
