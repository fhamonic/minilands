import os
import subprocess
import threading
import time
import traceback
from tkinter import Tk, Label, Button, Entry, StringVar
from picamera2 import Picamera2, Preview


class TimelapseApp:
    def __init__(self, master):
        self.master = master
        master.title("Raspberry Pi Timelapse")

        # Initialize camera
        try:
            self.picam2 = Picamera2()
            self.picam2.start_preview(Preview.QT)
            self.picam2.start()
        except Exception as e:
            print("Camera initialization failed:", e)
            traceback.print_exc()
            self.picam2 = None

        # Variables
        self.folder_path = StringVar()
        self.interval = StringVar(value="5")  # Default 5 seconds
        self.running = False
        self.thread = None
        self.preview_active = True

        # GUI Layout
        Label(master, text="Save Folder:").grid(row=0, column=0, padx=5, pady=5)
        Label(
            master, textvariable=self.folder_path, width=40, anchor="w", relief="sunken"
        ).grid(row=0, column=1, padx=5)
        Button(master, text="Browse", command=self.select_folder).grid(
            row=0, column=2, padx=5
        )

        Label(master, text="Interval (seconds):").grid(row=1, column=0, padx=5, pady=5)
        Entry(master, textvariable=self.interval, width=10).grid(
            row=1, column=1, sticky="w", padx=5
        )

        self.start_button = Button(
            master, text="Start Timelapse", command=self.start_timelapse
        )
        self.start_button.grid(row=2, column=0, padx=5, pady=10)

        self.stop_button = Button(
            master, text="Stop Timelapse", command=self.stop_timelapse, state="disabled"
        )
        self.stop_button.grid(row=2, column=1, padx=5, pady=10)

        self.status_label = Label(master, text="Status: Idle", fg="blue")
        self.status_label.grid(row=3, column=0, columnspan=3, pady=5)

    def select_folder(self):
        # Zenity is used for folder selection
        result = subprocess.run(
            [
                "zenity",
                "--file-selection",
                "--directory",
                "--title=Select or Create Folder",
            ],
            capture_output=True,
            text=True,
        )
        folder = result.stdout.strip()
        if folder:
            os.makedirs(folder, exist_ok=True)
            self.folder_path.set(folder)

    def start_timelapse(self):
        if not self.picam2:
            self.status_label.config(text="Status: Camera not initialized", fg="red")
            return

        if not self.folder_path.get():
            self.status_label.config(text="Status: Please select a folder", fg="red")
            return

        try:
            interval = float(self.interval.get())
        except ValueError:
            self.status_label.config(text="Status: Invalid interval", fg="red")
            return

        if interval <= 0:
            self.status_label.config(text="Status: Interval must be > 0", fg="red")
            return

        self.running = True
        self.start_button.config(state="disabled")
        self.stop_button.config(state="normal")
        self.status_label.config(text="Status: Timelapse running...", fg="green")

        self.thread = threading.Thread(target=self.capture_loop, args=(interval,))
        self.thread.daemon = True  # Ensure thread ends with program
        self.thread.start()

    def capture_loop(self, interval):
        counter = 0
        while self.running:
            try:
                filename = os.path.join(self.folder_path.get(), f"{counter:08d}.jpg")
                if self.picam2:
                    self.picam2.capture_file(filename)
                    print(f"Captured {filename}")
                else:
                    print("Camera not available — skipping capture.")
                counter += 1
                time.sleep(interval)
            except Exception as e:
                print("Error during capture:", e)
                traceback.print_exc()
                self.running = False
                break

        self.status_label.config(text="Status: Timelapse stopped", fg="blue")

    def stop_timelapse(self):
        self.running = False
        self.start_button.config(state="normal")
        self.stop_button.config(state="disabled")

    def on_close(self):
        print("Closing application...")
        self.stop_timelapse()

        # Stop camera preview safely
        try:
            if self.picam2:
                self.picam2.stop_preview()
                self.picam2.stop()
        except Exception as e:
            print("Error stopping camera:", e)

        # Wait for thread to finish cleanly
        if self.thread and self.thread.is_alive():
            self.running = False
            self.thread.join(timeout=2)

        self.master.destroy()


if __name__ == "__main__":
    root = Tk()
    app = TimelapseApp(root)
    root.protocol("WM_DELETE_WINDOW", app.on_close)
    root.mainloop()
