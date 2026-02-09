from flask import Flask, render_template, Response, jsonify
import cv2
import json
from parking_detector import ParkingDetector

app = Flask(__name__)

# Camera source: 0 = webcam, ya "parking.mp4"
camera = cv2.VideoCapture(0)

# Parking detector instance
detector = ParkingDetector("slots.json")


# ==============================
# Generate frames for live feed
# ==============================
def generate_frames():
    while True:
        success, frame = camera.read()
        if not success:
            break

        # NEW detection logic
        frame, vacant, occupied = detector.process_frame(frame)

        ret, buffer = cv2.imencode(".jpg", frame)
        frame_bytes = buffer.tobytes()

        yield (
            b"--frame\r\n"
            b"Content-Type: image/jpeg\r\n\r\n"
            + frame_bytes
            + b"\r\n"
        )


# ==============================
# Home Page
# ==============================
@app.route("/")
def index():
    try:
        with open("slots.json") as f:
            slots = json.load(f)
    except FileNotFoundError:
        slots = {}

    total = len(slots)
    vacant = sum(1 for s in slots.values() if s == "Vacant")
    occupied = total - vacant

    return render_template(
        "index.html",
        slots=slots,
        total=total,
        vacant=vacant,
        occupied=occupied
    )


# ==============================
# Status API (for dashboard / JS)
# ==============================
@app.route("/status")
def status():
    try:
        with open("slots.json") as f:
            slots = json.load(f)
    except FileNotFoundError:
        slots = {}

    total = len(slots)
    vacant = sum(1 for s in slots.values() if s == "Vacant")
    occupied = total - vacant

    return jsonify({
        "total": total,
        "vacant": vacant,
        "occupied": occupied
    })


# ==============================
# Video Feed Route
# ==============================
@app.route("/video_feed")
def video_feed():
    return Response(
        generate_frames(),
        mimetype="multipart/x-mixed-replace; boundary=frame"
    )


# ==============================
# Run Flask App
# ==============================
if __name__ == "__main__":
    app.run(debug=True)
