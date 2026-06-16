from flask import Flask, jsonify
from flask_cors import CORS

import cv2
import mediapipe as mp
import threading

from ultralytics import YOLO

# ----------------------------------------
# FLASK
# ----------------------------------------

app = Flask(__name__)

CORS(app)

# ----------------------------------------
# YOLO MODEL
# ----------------------------------------

model = YOLO("yolov8n.pt")

# ----------------------------------------
# MEDIAPIPE
# ----------------------------------------

mp_face_mesh = mp.solutions.face_mesh

face_mesh = mp_face_mesh.FaceMesh(
    static_image_mode=False,
    max_num_faces=5,
    refine_landmarks=True,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

# ----------------------------------------
# CAMERA
# ----------------------------------------

cap = cv2.VideoCapture(0)

# ----------------------------------------
# GLOBAL VARIABLES
# ----------------------------------------

current_direction = "CENTER"

warning_message = "NO WARNING"

# ----------------------------------------
# SUSPICIOUS OBJECTS
# ----------------------------------------

electronic_devices = [

    "cell phone",
    "laptop",
    "keyboard",
    "mouse",
    "remote",
    "tv",

    # Suspicious objects

    "book",
    "bottle",
    "cup",
    "backpack",
    "handbag"
]

# ----------------------------------------
# CAMERA LOOP
# ----------------------------------------

def camera_loop():

    global current_direction
    global warning_message

    while True:

        success, frame = cap.read()

        if not success:
            continue

        # Mirror effect

        frame = cv2.flip(frame, 1)

        # RGB conversion

        rgb_frame = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2RGB
        )

        # Face detection

        results = face_mesh.process(
            rgb_frame
        )

        direction = "CENTER"

        warning_list = []

        # ----------------------------------------
        # FACE DETECTION
        # ----------------------------------------

        if results.multi_face_landmarks:

            total_faces = len(
                results.multi_face_landmarks
            )

            # Multiple persons

            if total_faces > 1:

                warning_list.append(
                    "MULTIPLE PERSONS DETECTED"
                )

            for face_landmarks in (
                results.multi_face_landmarks
            ):

                nose = face_landmarks.landmark[1]

                left_face = (
                    face_landmarks.landmark[234]
                )

                right_face = (
                    face_landmarks.landmark[454]
                )

                nose_x = nose.x
                nose_y = nose.y

                left_x = left_face.x
                right_x = right_face.x

                # Face center

                face_center_x = (
                    left_x + right_x
                ) / 2

                # ----------------------------------------
                # LEFT / RIGHT
                # ----------------------------------------

                horizontal_diff = (
                    nose_x - face_center_x
                )

                if horizontal_diff < -0.025:

                    direction = "LEFT"

                elif horizontal_diff > 0.025:

                    direction = "RIGHT"

                else:

                    direction = "CENTER"

                # ----------------------------------------
                # UP / DOWN
                # ----------------------------------------

                if nose_y < 0.40:

                    direction = "UP"

                elif nose_y > 0.60:

                    direction = "DOWN"

        else:

            warning_list.append(
                "NO PERSON DETECTED"
            )

        current_direction = direction

        # ----------------------------------------
        # YOLO OBJECT DETECTION
        # ----------------------------------------

        yolo_results = model(frame)

        detected_devices = []

        for r in yolo_results:

            boxes = r.boxes

            for box in boxes:

                cls = int(box.cls[0])

                class_name = model.names[cls]

                confidence = float(
                    box.conf[0]
                )

                # Ignore low confidence

                if confidence < 0.50:
                    continue

                # ----------------------------------------
                # DEVICE DETECTION
                # ----------------------------------------

                if class_name in electronic_devices:

                    # Phone detection

                    if class_name == "cell phone":

                        detected_devices.append(
                            "CELL PHONE DETECTED"
                        )

                    # Laptop detection

                    elif class_name == "laptop":

                        detected_devices.append(
                            "LAPTOP DETECTED"
                        )

                    # Suspicious objects

                    else:

                        detected_devices.append(
                            "SUSPECTED DEVICE DETECTED"
                        )

                    # Rectangle box

                    x1, y1, x2, y2 = map(
                        int,
                        box.xyxy[0]
                    )

                    cv2.rectangle(
                        frame,
                        (x1, y1),
                        (x2, y2),
                        (0, 0, 255),
                        3
                    )

                    # Label

                    cv2.putText(
                        frame,
                        class_name.upper(),
                        (x1, y1 - 10),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.8,
                        (0, 0, 255),
                        2
                    )

                # ----------------------------------------
                # PERSON SIZE CHECK
                # ----------------------------------------

                if class_name == "person":

                    x1, y1, x2, y2 = map(
                        int,
                        box.xyxy[0]
                    )

                    person_width = x2 - x1

                    # Suspicious activity

                    if person_width < 250:

                        detected_devices.append(
                            "SUSPICIOUS ACTIVITY DETECTED"
                        )

        # ----------------------------------------
        # DEVICE WARNINGS
        # ----------------------------------------

        if detected_devices:

            unique_devices = list(
                set(detected_devices)
            )

            warning_list.extend(
                unique_devices
            )

        # ----------------------------------------
        # FINAL WARNING
        # ----------------------------------------

        if warning_list:

            warning_message = " | ".join(
                warning_list
            )

        else:

            warning_message = "NO WARNING"

        # ----------------------------------------
        # DISPLAY TEXT
        # ----------------------------------------

        cv2.putText(
            frame,
            f"Direction: {direction}",
            (30, 50),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0, 255, 0),
            2
        )

        cv2.putText(
            frame,
            f"Warning: {warning_message}",
            (30, 100),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 0, 255),
            2
        )

        # ----------------------------------------
        # SHOW CAMERA
        # ----------------------------------------

        cv2.imshow(
            "AI Proctoring System",
            frame
        )

        # PRESS Q TO EXIT

        if cv2.waitKey(1) & 0xFF == ord('q'):

            break

    cap.release()

    cv2.destroyAllWindows()

# ----------------------------------------
# START CAMERA THREAD
# ----------------------------------------

threading.Thread(
    target=camera_loop,
    daemon=True
).start()

# ----------------------------------------
# API
# ----------------------------------------

@app.route("/direction")

def get_direction():

    return jsonify({

        "direction": current_direction,

        "warning": warning_message

    })

# ----------------------------------------
# RUN SERVER
# ----------------------------------------

if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True
    )