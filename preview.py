from picamera2 import Picamera2, Preview
from time import sleep

picam2 = Picamera2()
picam2.configure(picam2.create_still_configuration())
picam2.start_preview(Preview.QT)
picam2.start()

sleep(10000)

picam2.stop()