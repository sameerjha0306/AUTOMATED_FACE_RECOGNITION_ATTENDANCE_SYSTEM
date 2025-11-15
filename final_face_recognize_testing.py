import tkinter as tk
from tkinter import messagebox
import cv2
import face_recognition
import pickle
import dlib
from imutils import face_utils
import numpy as np
from pymongo import MongoClient as mc
from certifi import where
from datetime import datetime

# === MongoDB Setup ===
auth_path = "C:\\Users\\HP\\Downloads\\FaceRecognitionProject-main\\FaceRecognitionProject-main\\auth.txt"
with open(auth_path) as f:
    auth = f.read().splitlines()

if len(auth) != 3:
    raise ValueError("auth.txt must have 3 lines: username, password, cluster name.")

uri = f"mongodb+srv://{auth[0]}:{auth[1]}@{auth[2]}/?retryWrites=true&w=majority"
client = mc(uri, tlsCAFile=where())
db = client["Final"]
coll_class = db["class"]
coll_att = db["att"]

# === Load Face Encodings ===
model_path = "C:\\Users\\HP\\Downloads\\FaceRecognitionProject-main\\FaceRecognitionProject-main\\_attendance_model_svm.sav"
with open(model_path, "rb") as f:
    model_data = pickle.load(f)

X_train = model_data["encodings"]
y_train = model_data["retids"]
model = model_data["model"]

# === Dlib Setup for Blink Detection ===
predictor_path = "C:\\Users\\HP\Downloads\\FaceRecognitionProject-main\\FaceRecognitionProject-main\\backup\\shape_predictor_68_face_landmarks.dat"
detector = dlib.get_frontal_face_detector()
predictor = dlib.shape_predictor(predictor_path)

def eye_aspect_ratio(eye):
    A = np.linalg.norm(eye[1] - eye[5])
    B = np.linalg.norm(eye[2] - eye[4])
    C = np.linalg.norm(eye[0] - eye[3])
    return (A + B) / (2.0 * C)

EYE_AR_THRESH = 0.23
EYE_AR_CONSEC_FRAMES = 2

# === GUI Setup ===
root = tk.Tk()
root.title("Face Recognition Attendance")
root.geometry("400x200")

class_var = tk.StringVar()
period_var = tk.StringVar()

tk.Label(root, text="Class Code (e.g., 6csb):").pack()
tk.Entry(root, textvariable=class_var).pack()

tk.Label(root, text="Period (1-7):").pack()
tk.Entry(root, textvariable=period_var).pack()

def start_attendance():
    class_code = class_var.get().strip()
    period = period_var.get().strip()

    try:
        period = int(period)
        if period < 1 or period > 7:
            raise ValueError
    except:
        messagebox.showerror("Error", "Invalid period number.")
        return

    retids_marked_present = set()
    cap = cv2.VideoCapture(0)
    blink_counter = {}
    liveness_passed = {}

    if not cap.isOpened():
        messagebox.showerror("Error", "Failed to open webcam.")
        return

    messagebox.showinfo("Info", "Press 'q' to quit the webcam window.")

    while True:
        success, frame = cap.read()
        if not success:
            break

        small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
        rgb_small_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)

        face_locations = face_recognition.face_locations(rgb_small_frame)
        face_encodings = face_recognition.face_encodings(rgb_small_frame, face_locations)

        for face_encoding, face_location in zip(face_encodings, face_locations):
            prediction = model.predict([face_encoding])[0]

            top, right, bottom, left = [v * 4 for v in face_location]
            face = dlib.rectangle(left, top, right, bottom)
            shape = predictor(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY), face)
            shape_np = face_utils.shape_to_np(shape)

            leftEye = shape_np[36:42]
            rightEye = shape_np[42:48]
            leftEAR = eye_aspect_ratio(leftEye)
            rightEAR = eye_aspect_ratio(rightEye)
            ear = (leftEAR + rightEAR) / 2.0

            if ear < EYE_AR_THRESH:
                blink_counter[prediction] = blink_counter.get(prediction, 0) + 1
            else:
                if blink_counter.get(prediction, 0) >= EYE_AR_CONSEC_FRAMES:
                    liveness_passed[prediction] = True
                blink_counter[prediction] = 0

            if liveness_passed.get(prediction, False) and prediction not in retids_marked_present:
                retids_marked_present.add(prediction)
                print(f"✅ {prediction} marked present.")

            color = (0, 255, 0) if liveness_passed.get(prediction, False) else (0, 0, 255)
            cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
            cv2.putText(frame, str(prediction), (left, top - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)

        cv2.imshow("Attendance Recognition", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()

    today = datetime.today().strftime("%Y-%m-%d")
    for retid in retids_marked_present:
        coll_att.update_one(
            {"RETID": retid},
            {"$set": {f"{today}.P{period}": 3}},
            upsert=True,
        )

    messagebox.showinfo("Done", f"Attendance marked. Total present: {len(retids_marked_present)}")

tk.Button(root, text="Start Attendance", command=start_attendance, bg="green", fg="white").pack(pady=10)

root.mainloop()