# AUTOMATED_FACE_RECOGNITION_ATTENDANCE_SYSTEM

📘 Face Recognition Attendance System
Automated Attendance Using Face Recognition, SVM, Liveness Detection & MongoDB

This project is a complete Face Recognition–based Attendance Management System that allows:

✅ Student face dataset creation
✅ Face encoding & SVM model training
✅ Real-time face recognition
✅ Blink-based liveness detection (anti-spoofing)
✅ Manual & automated attendance marking
✅ Attendance viewing & exporting (daily, weekly, monthly)
✅ MongoDB cloud database integration
✅ Multi-tab GUI built with Tkinter

📂 Project Structure

FaceRecognitionProject/
│
├── dataset/                       # Folder auto-filled with captured face images
│   └── <RETID>/                   # Each student’s folder
│
├── _attendance_model_svm.sav      # Trained face recognition model
├── _attendance_model.sav          # Old/alternative model
│
├── capture_faces.py               # Capture images & build dataset
├── train_model_svm.py             # Train SVM face recognition model
│
├── attendance_gui_main.py         # Face recognition attendance GUI (with liveness)
├── attendance_gui_mark_manual.py  # Manual marking + recognition helper
├── attendance_gui_view.py         # Final attendance view, export, filters
│
├── auth.txt                       # MongoDB login credentials
└── README.md

🛠️ Technology Stack

Programming Language
   Python 3.8–3.12
Libraries
   OpenCV
   face_recognition
   dlib + 68 facial landmarks model
   numpy
   scikit-learn
   pymongo
   tkinter + ttk
   pandas
   dataframe_image
   tkcalendar
Database
   MongoDB Atlas (cloud)

🔐 MongoDB Setup

Create a file:
  auth.txt

Containing 3 lines:
  USERNAME
  PASSWORD
  CLUSTER_NAME

Example cluster URL built in code:
mongodb+srv://<username>:<password>@<cluster>/?retryWrites=true&w=majority

Database used:
Final
 ├── class   # stores class → student RETIDs
 └── att     # stores attendance data

📸 1. Capture Face Dataset

Run:
  python capture_faces.py
    Enter RETID (e.g., 21MCA001)
    Press SPACE to capture images
    Press Q to quit
Images stored in:
    dataset/<RETID>/

🧠 2. Train SVM Face Recognition Model
    Run:
     python train_model_svm.py

This script:

✔ Loads dataset
✔ Generates face encodings using face_recognition
✔ Trains an SVM classifier
✔ Saves the model to _attendance_model_svm.sav

🟩 3. Attendance with Live Face Recognition + Liveness Detection
      Run:
        python attendance_gui_main.py


Features:

Real-time webcam face recognition
Blink-based liveness detection (anti-spoof spoofing)
Marks attendance in MongoDB under:
     YYYY-MM-DD → P1–P7

Press Q to exit webcam
Shows GUI to choose class & period


🟦 4. Manual Attendance + Image/Webcam Recognition
      Run:
       python attendance_gui_mark_manual.py

Features:

✔ Load class students
✔ Select students manually (checkbox)
✔ Import RETIDs from text file
✔ Webcam face recognition (capture frame)
✔ Recognize faces from image
✔ Export CSV

🟧 5. Final Attendance Viewer + Exporter
      Run:
        python attendance_gui_view.py

Tabs included:

🧑‍🏫 Class Attendance by Date
        View full class attendance
        Export PNG + Excel

🧍 Individual Student History
        View complete date-wise attendance of a RETID

🔍 Filter Present/Absent
        Class · Date · Status filtering

📆 Weekly / Monthly Export
        Choose date range
        Export Excel for whole class

📑 Attendance Encoding Format

In MongoDB:

"RETID": "21MCA001",
"2025-01-12": {
    "P1": 3,
    "P2": 1,
    "P3": 3
}

Where:

   3 = Present
   1 = Absent


⚙️ Dependencies Installation

Install all required packages:
          pip install opencv-python face_recognition dlib numpy scikit-learn pandas dataframe_image pymongo tkcalendar

If dlib fails, install wheel from:
          https://pypi.org/simple/dlib/
 

🔍 Dlib Landmark Model
     Download:
         shape_predictor_68_face_landmarks.dat

  Place it in:
         backup/shape_predictor_68_face_landmarks.dat


🎯 Features Summary
✔ Fully Automated Attendance

Using face recognition + SVM classifier.
✔ Anti-Spoofing
    Blink-based liveness detection using eye aspect ratio (EAR).

✔ Flexible GUI
    3 separate GUI modules:
        Auto face attendance
        Manual + recognition
        Visual analytics + export

✔ MongoDB Cloud Storage
    All records safely stored online.

✔ Export Options
    CSV, Excel, PNG attendance sheets.






























