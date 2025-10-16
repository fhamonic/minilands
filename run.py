import os
import subprocess
import threading
import time
from tkinter import Tk, Label, Button, Entry, StringVar, filedialog
from picamera2 import Picamera2, Preview


class TimelapseApp:
    def __init__(self, master):
        self.master = master
        master.title("Raspberry Pi Timelapse")

        # Initialize camera
        self.picam2 = Picamera2()
        self.picam2.start_preview(Preview.QTGL)
        self.picam2.start()

        # Variables
        self.folder_path = StringVar()
        self.interval = StringVar(value="5")  # Default 5 seconds
        self.running = False
        self.thread = None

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
        if not self.folder_path.get():
            self.status_label.config(text="Status: Please select a folder", fg="red")
            return

        try:
            interval = float(self.interval.get())
        except ValueError:
            self.status_label.config(text="Status: Invalid interval", fg="red")
            return

        self.running = True
        self.start_button.config(state="disabled")
        self.stop_button.config(state="normal")
        self.status_label.config(text="Status: Timelapse running...", fg="green")

        self.thread = threading.Thread(target=self.capture_loop, args=(interval,))
        self.thread.start()

    def capture_loop(self, interval):
        counter = 0
        while self.running:
            filename = os.path.join(self.folder_path.get(), f"img_{counter:04d}.jpg")
            self.picam2.capture_file(filename)
            print(f"Captured {filename}")
            counter += 1
            time.sleep(interval)
        self.status_label.config(text="Status: Timelapse stopped", fg="blue")

    def stop_timelapse(self):
        self.running = False
        self.start_button.config(state="normal")
        self.stop_button.config(state="disabled")

    def on_close(self):
        self.stop_timelapse()
        self.picam2.stop_preview()
        self.picam2.stop()
        self.master.destroy()


if __name__ == "__main__":
    root = Tk()
    app = TimelapseApp(root)
    root.protocol("WM_DELETE_WINDOW", app.on_close)
    root.mainloop()
