import cv2
import os

# Step 1: Ask for RETID
retid = input("Enter RETID (e.g. 21MCA001): ").strip()

# Step 2: Create dataset folder
dataset_dir = "dataset"
retid_dir = os.path.join(dataset_dir, retid)
os.makedirs(retid_dir, exist_ok=True)

# Step 3: Open webcam
cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("❌ Could not open camera. Exiting.")
    exit()

print("✅ Camera opened successfully.")
print("📸 Press SPACE to capture an image.")
print("🔴 Press 'q' to quit.")

count = 0

# Step 4: Frame capture loop
while True:
    ret, frame = cap.read()
    if not ret:
        print("⚠️ Failed to grab frame.")
        break

    cv2.imshow("Capture Faces", frame)

    key = cv2.waitKey(1)

    if key % 256 == 32:  # SPACE key
        img_name = f"{retid}_{count}.jpg"
        img_path = os.path.join(retid_dir, img_name)
        cv2.imwrite(img_path, frame)
        print(f"✅ Saved: {img_path}")
        count += 1

    elif key & 0xFF == ord('q'):
        print("👋 Quitting capture.")
        break

# Step 5: Release and destroy
cap.release()
cv2.destroyAllWindows()