import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import DateEntry
from pymongo import MongoClient as mc
from certifi import where
from datetime import datetime, timedelta
import pandas as pd
import dataframe_image as dfi

# ===== MongoDB Connection =====
with open("C:\\Users\\HP\\Downloads\\FaceRecognitionProject-main\\FaceRecognitionProject-main\\auth.txt") as f:
    auth = f.read().splitlines()
if len(auth) != 3:
    raise ValueError("auth.txt must contain username, password, cluster name")

uri = f"mongodb+srv://{auth[0]}:{auth[1]}@{auth[2]}/?retryWrites=true&w=majority"
client = mc(uri, tlsCAFile=where())
db = client['Final']
class_coll = db['class']
att_coll = db['att']

# ===== Helper =====
def fetch_class_retids(class_code):
    data = class_coll.find_one({'class': class_code}, {'students.RETID': 1})
    return [s['RETID'] for s in data['students']] if data else []

# ===== GUI Setup =====
root = tk.Tk()
root.title("📊 Final View Attendance")
root.geometry("1000x650")

notebook = ttk.Notebook(root)
notebook.pack(fill="both", expand=True)

style = ttk.Style()
style.configure("Treeview.Heading", font=("Arial", 10, "bold"))

# ===== Tab 1: Class Attendance by Date =====
tab1 = ttk.Frame(notebook)
notebook.add(tab1, text="🧑‍🏫 Class Attendance")

tk.Label(tab1, text="Class:").pack()
class_var1 = tk.StringVar()
tk.Entry(tab1, textvariable=class_var1).pack()

tk.Label(tab1, text="Date:").pack()
date_picker1 = DateEntry(tab1, date_pattern='yyyy-mm-dd')
date_picker1.pack()

tree1 = ttk.Treeview(tab1, columns=("RETID", "Periods", "Status"), show="headings")
for col in ("RETID", "Periods", "Status"):
    tree1.heading(col, text=col)
    tree1.column(col, anchor="center", width=150)
tree1.pack(expand=True, fill="both")

tree1.tag_configure("Present", background="#ccffcc")
tree1.tag_configure("Absent", background="#ffcccc")

def view_class_attendance():
    C = class_var1.get().strip()
    D = date_picker1.get_date().strftime("%Y-%m-%d")
    retids = fetch_class_retids(C)
    if not retids:
        messagebox.showerror("Error", "Invalid class code.")
        return

    records = []
    for rid in retids:
        doc = att_coll.find_one({"RETID": rid}, {D: 1})
        present = sum(1 for v in doc.get(D, {}).values() if v == 3) if doc else 0
        records.append((rid, present, "Present" if present else "Absent"))

    for row in tree1.get_children(): tree1.delete(row)
    for r in records:
        tag = "Present" if r[2] == "Present" else "Absent"
        tree1.insert("", "end", values=r, tags=(tag,))

    df = pd.DataFrame(records, columns=["RETID", "Periods", "Status"])
    filename_base = f"{C}_{D}"
    dfi.export(df.style.applymap(lambda x: "background-color: lightgreen" if x == "Present" else
                                           "background-color: salmon" if x == "Absent" else ""),
               f"{filename_base}.png")
    df.to_excel(f"{filename_base}.xlsx", index=False)
    messagebox.showinfo("Saved", f"Exported:\n{filename_base}.png\n{filename_base}.xlsx")

tk.Button(tab1, text="📊 View Attendance", command=view_class_attendance, bg="green", fg="white").pack(pady=5)

# ===== Tab 2: Individual Student History =====
tab2 = ttk.Frame(notebook)
notebook.add(tab2, text="🧍 Student History")

tk.Label(tab2, text="RETID:").pack()
retid_var = tk.StringVar()
tk.Entry(tab2, textvariable=retid_var).pack()

tree2 = ttk.Treeview(tab2, show="headings")
tree2.pack(expand=True, fill="both")

def view_student_history():
    rid = retid_var.get().strip()
    doc = att_coll.find_one({"RETID": rid}, {"_id": 0, "RETID": 1})
    if not doc:
        messagebox.showerror("Not Found", "RETID not found.")
        return
    doc = att_coll.find_one({"RETID": rid}, {"_id": 0, "RETID": 1})
    data = att_coll.find_one({"RETID": rid})
    df = pd.DataFrame()
    if data:
        dates = sorted(data.keys())
        recs = []
        for date_key in dates:
            if date_key == "RETID": continue
            present = sum(1 for v in data[date_key].values() if v == 3)
            recs.append((date_key, present))
        df = pd.DataFrame(recs, columns=["Date", "Periods Present"])

    for row in tree2.get_children(): tree2.delete(row)
    tree2["columns"] = list(df.columns)
    for col in df.columns:
        tree2.heading(col, text=col)
        tree2.column(col, anchor="center", width=150)
    for _, row in df.iterrows():
        tree2.insert("", "end", values=list(row))

tk.Button(tab2, text="📖 View History", command=view_student_history, bg="blue", fg="white").pack(pady=5)

# ===== Tab 3: Filter by Present/Absent =====
tab3 = ttk.Frame(notebook)
notebook.add(tab3, text="🔍 Filter Present/Absent")

tk.Label(tab3, text="Class:").pack()
class_var3 = tk.StringVar()
tk.Entry(tab3, textvariable=class_var3).pack()

tk.Label(tab3, text="Date:").pack()
date_picker3 = DateEntry(tab3, date_pattern='yyyy-mm-dd')
date_picker3.pack()

tk.Label(tab3, text="Filter:").pack()
filter_var = tk.StringVar(value="All")
ttk.Combobox(tab3, textvariable=filter_var, values=["All", "Present", "Absent"]).pack()

tree3 = ttk.Treeview(tab3, columns=("RETID", "Status"), show="headings")
for col in ("RETID", "Status"):
    tree3.heading(col, text=col)
    tree3.column(col, anchor="center", width=150)
tree3.pack(expand=True, fill="both")

def view_filtered():
    C = class_var3.get().strip()
    D = date_picker3.get_date().strftime("%Y-%m-%d")
    retids = fetch_class_retids(C)
    if not retids:
        messagebox.showerror("Error", "Invalid class.")
        return
    filter_status = filter_var.get()
    results = []
    for rid in retids:
        doc = att_coll.find_one({"RETID": rid}, {D: 1})
        present = sum(1 for v in doc.get(D, {}).values() if v == 3) if doc else 0
        status = "Present" if present else "Absent"
        if filter_status == "All" or status == filter_status:
            results.append((rid, status))

    for row in tree3.get_children(): tree3.delete(row)
    for r in results:
        tag = "Present" if r[1] == "Present" else "Absent"
        tree3.insert("", "end", values=r, tags=(tag,))

tk.Button(tab3, text="🔍 Filter", command=view_filtered, bg="orange").pack(pady=5)

# ===== Tab 4: Weekly/Monthly Export =====
tab4 = ttk.Frame(notebook)
notebook.add(tab4, text="📆 Range Export")

tk.Label(tab4, text="Class:").pack()
class_var4 = tk.StringVar()
tk.Entry(tab4, textvariable=class_var4).pack()

tk.Label(tab4, text="From Date:").pack()
from_picker = DateEntry(tab4, date_pattern='yyyy-mm-dd')
from_picker.pack()

tk.Label(tab4, text="To Date:").pack()
to_picker = DateEntry(tab4, date_pattern='yyyy-mm-dd')
to_picker.pack()

def export_range():
    C = class_var4.get().strip()
    start = from_picker.get_date()
    end = to_picker.get_date()
    if start > end:
        messagebox.showerror("Error", "Start date must be before end date.")
        return
    retids = fetch_class_retids(C)
    if not retids:
        messagebox.showerror("Error", "Invalid class.")
        return

    date_list = [(start + timedelta(i)).strftime("%Y-%m-%d") for i in range((end-start).days + 1)]
    records = []
    for rid in retids:
        row = {"RETID": rid}
        doc = att_coll.find_one({"RETID": rid})
        for d in date_list:
            count = sum(1 for v in doc.get(d, {}).values() if v == 3) if doc and d in doc else 0
            row[d] = count
        records.append(row)

    df = pd.DataFrame(records)
    filename = f"{C}{start.strftime('%Y%m%d')}_to{end.strftime('%Y%m%d')}.xlsx"
    df.to_excel(filename, index=False)
    messagebox.showinfo("Exported", f"Excel saved as {filename}")

tk.Button(tab4, text="📤 Export Attendance", command=export_range, bg="purple", fg="white").pack(pady=10)

# ===== Start GUI =====
root.mainloop()