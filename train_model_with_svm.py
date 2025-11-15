import os
import cv2
import face_recognition
import pickle
from sklearn.svm import SVC
from sklearn.preprocessing import LabelEncoder
import numpy as np

# === Path Setup ===
dataset_dir = "dataset"
model_path = "_attendance_model_svm.sav"

# === Load Images and Labels ===
encodings = []
retid_labels = []

print("📂 Loading dataset and generating face encodings...")

for retid_folder in os.listdir(dataset_dir):
    person_dir = os.path.join(dataset_dir, retid_folder)

    if not os.path.isdir(person_dir):
        continue

    for image_name in os.listdir(person_dir):
        image_path = os.path.join(person_dir, image_name)

        image = cv2.imread(image_path)
        if image is None:
            print(f"⚠️ Could not read image: {image_path}")
            continue

        rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        boxes = face_recognition.face_locations(rgb, model="hog")
        encs = face_recognition.face_encodings(rgb, boxes)

        if len(encs) == 1:
            encodings.append(encs[0])
            retid_labels.append(retid_folder)
        else:
            print(f"⚠️ Skipping {image_path} - found {len(encs)} faces")

num_classes = len(set(retid_labels))
print(f"✅ Collected {len(encodings)} encodings from {num_classes} students.")

if num_classes < 2:
    print("❌ Need at least 2 different people in dataset to train model.")
    exit()

# === Encode Labels ===
label_encoder = LabelEncoder()
encoded_labels = label_encoder.fit_transform(retid_labels)

# === Train SVM Classifier ===
print("🧠 Training SVM model...")
clf = SVC(kernel='linear', probability=True)
clf.fit(encodings, encoded_labels)

# === Save the model and all data ===
print(f"💾 Saving trained model to {model_path}")
with open(model_path, "wb") as f:
    pickle.dump({
        "model": clf,
        "label_encoder": label_encoder,
        "encodings": encodings,
        "retids": retid_labels
    }, f)

print("✅ Training complete. Model saved successfully.")