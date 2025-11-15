import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pymongo import MongoClient
from certifi import where
from datetime import date, datetime
import pandas as pd
import dataframe_image as dfi
import face_recognition
import cv2
import pickle
import os

# ========== MongoDB Setup ==========
with open("C:\\Users\\HP\\Downloads\\FaceRecognitionProject-main\\FaceRecognitionProject-main\\auth.txt") as f:
    auth = f.read().splitlines()

if len(auth) != 3:
    raise ValueError("auth.txt must contain 3 lines: username, password, cluster name")

uri = f"mongodb+srv://{auth[0]}:{auth[1]}@{auth[2]}/?retryWrites=true&w=majority&appName=FaceRecognitionProject"
client = MongoClient(uri, tlsCAFile=where())
db = client['Final']
coll_class = db['class']
coll_att = db['att']

# ========== Load Face Recognition Model ==========
model_path = "C:\\Users\\HP\\Downloads\\FaceRecognitionProject-main\\FaceRecognitionProject-main\\_attendance_model.sav"
with open(model_path, "rb") as f:
    clf = pickle.load(f)

# ========== GUI Setup ==========
root = tk.Tk()
root.title("📸 Attendance System with Face Recognition")
root.geometry("950x700")

notebook = ttk.Notebook(root)
notebook.pack(fill="both", expand=True)

# ========== Tab 1: Mark Attendance ==========
tab1 = tk.Frame(notebook)
notebook.add(tab1, text="📋 Mark Attendance")

class_var = tk.StringVar()
period_var = tk.StringVar()

tk.Label(tab1, text="Class Code:").pack()
tk.Entry(tab1, textvariable=class_var).pack()

tk.Label(tab1, text="Period (1-7):").pack()
tk.Entry(tab1, textvariable=period_var).pack()

checkbox_frame = tk.Frame(tab1)
checkbox_frame.pack(pady=5, fill='both', expand=True)

retid_vars = {}

def load_students():
    class_code = class_var.get().strip()
    for widget in checkbox_frame.winfo_children():
        widget.destroy()
    retid_vars.clear()

    data = coll_class.find_one({"class": class_code}, {"students.RETID": 1})
    if not data:
        messagebox.showerror("Error", "Invalid class code.")
        return

    for stu in data["students"]:
        var = tk.BooleanVar()
        cb = tk.Checkbutton(checkbox_frame, text=stu["RETID"], variable=var)
        cb.var = var
        cb.ret_id = stu["RETID"]
        cb.pack(anchor='w')
        retid_vars[stu["RETID"]] = var

def get_checked_ids():
    return [rid for rid, var in retid_vars.items() if var.get()]

def load_from_file():
    path = filedialog.askopenfilename(filetypes=[("Text/CSV Files", "*.txt *.csv")])
    if not path:
        return
    with open(path) as f:
        ids = [line.strip() for line in f.readlines()]
    for rid in ids:
        if rid in retid_vars:
            retid_vars[rid].set(True)

def mark_attendance():
    C = class_var.get().strip()
    try:
        P = int(period_var.get())
        assert 1 <= P <= 7
    except:
        messagebox.showerror("Invalid", "Enter valid period (1-7)")
        return

    checked = get_checked_ids()
    if not C or not checked:
        messagebox.showerror("Missing", "Fill class, period, and select students")
        return

    all_ids = [s["RETID"] for s in coll_class.find_one({"class": C})["students"]]
    today = date.today().strftime("%Y-%m-%d")

    data = []
    for rid in all_ids:
        status = 3 if rid in checked else 1
        coll_att.update_one({"RETID": rid}, {"$set": {f"{today}.P{P}": status}}, upsert=True)
        data.append({"RETID": rid, "Status": "Present" if status == 3 else "Absent"})

    pd.DataFrame(data).to_csv(f"{C}_{today}.csv", index=False)
    messagebox.showinfo("Done", f"Marked {len(checked)} present.\nCSV saved.")

# ========== Face Recognition Handler ==========
def recognize_faces_from_image():
    img_path = filedialog.askopenfilename(filetypes=[("Images", "*.jpg *.png")])
    if not img_path:
        return
    try:
        img = face_recognition.load_image_file(img_path)
        encs = face_recognition.face_encodings(img)
        if not encs:
            messagebox.showwarning("No Face", "No faces found.")
            return
        recognized = set(clf.predict(encs))
        apply_recognized_ids(recognized)
    except Exception as e:
        messagebox.showerror("Error", f"Failed: {e}")

def recognize_faces_from_webcam():
    try:
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            raise Exception("Webcam not detected.")
        messagebox.showinfo("Webcam", "Press Q to capture and process frame.")
        recognized = set()

        while True:
            ret, frame = cap.read()
            if not ret:
                break
            cv2.imshow("Press Q to capture", frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                rgb = frame[:, :, ::-1]
                encs = face_recognition.face_encodings(rgb)
                if encs:
                    recognized.update(clf.predict(encs))
                break

        cap.release()
        cv2.destroyAllWindows()
        apply_recognized_ids(recognized)
    except Exception as e:
        messagebox.showerror("Error", str(e))

def apply_recognized_ids(recognized_ids):
    matched = 0
    for rid in recognized_ids:
        if rid in retid_vars:
            retid_vars[rid].set(True)
            matched += 1
    messagebox.showinfo("Recognition Complete", f"✅ {matched} recognized and marked present.")

tk.Button(tab1, text="🔄 Load Students", command=load_students).pack()
tk.Button(tab1, text="📂 Load RETIDs from File", command=load_from_file).pack()
tk.Button(tab1, text="📷 Recognize from Webcam", command=recognize_faces_from_webcam).pack(pady=3)
tk.Button(tab1, text="🖼️ Recognize from Image", command=recognize_faces_from_image).pack()
tk.Button(tab1, text="✅ Mark Attendance", command=mark_attendance, bg='green', fg='white').pack(pady=8)

# ========== Tab 2: View Attendance ==========
tab2 = tk.Frame(notebook)
notebook.add(tab2, text="📅 View Attendance")

view_class_var = tk.StringVar()
view_date_var = tk.StringVar()

tk.Label(tab2, text="Class Code:").pack()
tk.Entry(tab2, textvariable=view_class_var).pack()
tk.Label(tab2, text="Date (YYYY.MM.DD):").pack()
tk.Entry(tab2, textvariable=view_date_var).pack()

tree = ttk.Treeview(tab2, columns=("RETID", "Periods", "Status"), show="headings")
for col in ["RETID", "Periods", "Status"]:
    tree.heading(col, text=col)
    tree.column(col, anchor="center", width=150)
tree.tag_configure("Present", background="#ccffcc")
tree.tag_configure("Absent", background="#ffcccc")
tree.pack(fill='both', expand=True, pady=5)

def view_attendance():
    C = view_class_var.get().strip()
    try:
        D = datetime.strptime(view_date_var.get().strip(), "%Y.%m.%d").strftime("%Y-%m-%d")
    except:
        messagebox.showerror("Invalid Date", "Use format: YYYY.MM.DD")
        return

    class_data = coll_class.find_one({"class": C}, {"students.RETID": 1})
    if not class_data:
        messagebox.showerror("Invalid Class", f"No data for class: {C}")
        return

    retids = [s["RETID"] for s in class_data["students"]]
    records = []

    for rid in retids:
        doc = coll_att.find_one({"RETID": rid}, {D: 1})
        if not doc or D not in doc:
            records.append((rid, 0, "Absent"))
        else:
            present = sum(1 for v in doc[D].values() if v == 3)
            records.append((rid, present, "Present" if present else "Absent"))

    for i in tree.get_children():
        tree.delete(i)

    df = pd.DataFrame(records, columns=["RETID", "Periods", "Status"])
    for row in records:
        tag = "Present" if row[2] == "Present" else "Absent"
        tree.insert("", "end", values=row, tags=(tag,))
    dfi.export(df.style.applymap(lambda x: 'background-color: lightgreen' if x == 'Present' else 'background-color: salmon', subset=["Status"]), f"{C}_{D}.png")
    messagebox.showinfo("Exported", f"📁 Image saved as {C}_{D}.png")

tk.Button(tab2, text="📊 View Attendance", command=view_attendance).pack()

root.mainloop()