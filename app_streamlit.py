import streamlit as st
import cv2
import json
from parking_detector import ParkingDetector

st.set_page_config(page_title="Smart Parking System", layout="wide")

st.title("🚗 Smart Parking System with Camera")
st.markdown("AI-based parking slot detection using Computer Vision")

uploaded_video = st.file_uploader(
    "Upload Parking Video",
    type=["mp4", "avi", "mov"]
)

if uploaded_video:
    tfile = open("temp_video.mp4", "wb")
    tfile.write(uploaded_video.read())

    cap = cv2.VideoCapture("temp_video.mp4")

    detector = ParkingDetector("slots.json")

    frame_placeholder = st.empty()

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        frame, vacant, occupied = detector.process_frame(frame)

        st.markdown(
            f"### 🟢 Vacant: {vacant}  🔴 Occupied: {occupied}"
        )

        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        frame_placeholder.image(frame, use_column_width=True)

    cap.release()
