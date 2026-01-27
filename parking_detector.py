import cv2
import json

# Slot coordinates (x1, y1, x2, y2)
SLOTS = {
    "Slot1": (60, 100, 120, 160),
    "Slot2": (140, 100, 200, 160),
    "Slot3": (220, 100, 280, 160),
    "Slot4": (300, 100, 360, 160)
}

def detect_parking_slots(frame):
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    slot_status = {}

    for name, (x1, y1, x2, y2) in SLOTS.items():
        roi = gray[y1:y2, x1:x2]
        mean = roi.mean()
        # Brightness threshold logic: darker region = car present
        if mean < 100:
            slot_status[name] = "Occupied"
            color = (0, 0, 255)  # red
        else:
            slot_status[name] = "Vacant"
            color = (0, 255, 0)  # green

        cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
        cv2.putText(frame, name, (x1, y1 - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)

    with open("slots.json", "w") as f:
        json.dump(slot_status, f, indent=4)

    return frame
