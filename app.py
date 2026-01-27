from flask import Flask, render_template, Response, jsonify
import cv2
import json
from parking_detector import detect_parking_slots  # Make sure this file exists and works properly

app = Flask(__name__)
camera = cv2.VideoCapture(0)  # Use 0 for webcam or "parking.mp4" for video file


# --- Function to generate frames for live video feed ---
def generate_frames():
    while True:
        success, frame = camera.read()
        if not success:
            break
        frame = detect_parking_slots(frame)  # Call your detection function
        ret, buffer = cv2.imencode('.jpg', frame)
        frame_bytes = buffer.tobytes()
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')


# --- Route: Homepage ---
@app.route('/')
def index():
    try:
        with open("slots.json") as f:
            slots = json.load(f)
    except FileNotFoundError:
        slots = {}

    total = len(slots)
    vacant = sum(1 for s in slots.values() if s == "Vacant")
    occupied = total - vacant

    return render_template("index.html", slots=slots, total=total, vacant=vacant, occupied=occupied)


# --- Route: Status API ---
@app.route('/status')
def get_status():
    try:
        with open("slots.json") as f:
            slots = json.load(f)
    except FileNotFoundError:
        slots = {}

    total = len(slots)
    vacant = sum(1 for s in slots.values() if s == "Vacant")
    occupied = total - vacant

    data = {
        "total": total,
        "vacant": vacant,
        "occupied": occupied
    }
    return jsonify(data)


# --- Route: Video Feed ---
@app.route('/video_feed')
def video_feed():
    return Response(generate_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')


# --- Run the Flask App ---
if __name__ == "__main__":
    app.run(debug=True)
