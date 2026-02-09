import cv2
import json

class ParkingDetector:
    def __init__(self, slots_file="slots.json"):
        # Slot coordinates (x1, y1, x2, y2)
        self.SLOTS = {
            "Slot1": (60, 100, 120, 160),
            "Slot2": (140, 100, 200, 160),
            "Slot3": (220, 100, 280, 160),
            "Slot4": (300, 100, 360, 160)
        }
        self.slots_file = slots_file

    def process_frame(self, frame):
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        slot_status = {}
        vacant = 0
        occupied = 0

        for name, (x1, y1, x2, y2) in self.SLOTS.items():
            roi = gray[y1:y2, x1:x2]

            mean_intensity = roi.mean()

            # Simple brightness threshold logic
            if mean_intensity < 100:
                status = "Occupied"
                color = (0, 0, 255)  # Red
                occupied += 1
            else:
                status = "Vacant"
                color = (0, 255, 0)  # Green
                vacant += 1

            slot_status[name] = status

            # Draw rectangle & label
            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
            cv2.putText(
                frame,
                f"{name}: {status}",
                (x1, y1 - 8),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.45,
                color,
                1
            )

        # Save slot status (optional, useful for backend / API)
        with open(self.slots_file, "w") as f:
            json.dump(slot_status, f, indent=4)

        return frame, vacant, occupied
