import cv2
import tkinter as tk
from tkinter import messagebox, ttk
import pandas as pd
from datetime import datetime
import os
from fpdf import FPDF

# ---------- CONFIGURATION ----------
CASCADE_PATH = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
FACE_DIR = "faces"
EXCEL_FILE = "attendance.xlsx"

os.makedirs(FACE_DIR, exist_ok=True)

faceCascade = cv2.CascadeClassifier(CASCADE_PATH)
if faceCascade.empty():
    raise IOError(f"Cannot load cascade file from {CASCADE_PATH}")

cap = None
for i in range(3):
    cap = cv2.VideoCapture(i)
    if cap.isOpened():
        break

if cap is None or not cap.isOpened():
    raise IOError("Camera not accessible.")

if not os.path.exists(EXCEL_FILE):
    df = pd.DataFrame(columns=["Name", "Date", "Time", "Image"])
    df.to_excel(EXCEL_FILE, index=False, engine='openpyxl')

current_frame = None
current_faces = []
show_camera = True

# ---------- FUNCTIONS ----------

def camera_loop():
    global current_frame, current_faces, show_camera
    if not show_camera: return
    ret, frame = cap.read()
    if ret:
        current_frame = frame.copy() 
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        current_faces = faceCascade.detectMultiScale(gray, 1.3, 5)
        display_frame = frame.copy()
        for (x, y, w, h) in current_faces:
            cv2.rectangle(display_frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
        cv2.imshow("Attendance Camera - Press Q to Hide", display_frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        cv2.destroyAllWindows()
        show_camera = False
        return
    root.after(10, camera_loop)

def mark_attendance():
    global current_faces, current_frame
    if current_faces is None or len(current_faces) == 0:
        messagebox.showinfo("Info", "No face detected!")
        return
    name = name_entry.get().strip()
    if name == "":
        messagebox.showwarning("Input Error", "Please enter a name.")
        return
    x, y, w, h = current_faces[0]
    face_img = current_frame[y:y+h, x:x+w]
    now = datetime.now()
    date_str = now.strftime("%d-%m-%Y")
    time_str = now.strftime("%H:%M:%S")
    img_name = f"{name}_{date_str}_{time_str.replace(':','-')}.jpg"
    img_path = os.path.join(FACE_DIR, img_name)
    cv2.imwrite(img_path, face_img)
    try:
        df = pd.read_excel(EXCEL_FILE, engine='openpyxl')
        new_entry = pd.DataFrame([[name, date_str, time_str, img_path]], columns=df.columns)
        df = pd.concat([df, new_entry], ignore_index=True)
        df.to_excel(EXCEL_FILE, index=False, engine='openpyxl')
        messagebox.showinfo("Success", f"Attendance marked for {name}")
        name_entry.delete(0, tk.END)
    except Exception as e:
        messagebox.showerror("File Error", f"Could not update Excel: {e}")

def export_to_pdf(tree):
    data = []
    for child in tree.get_children():
        data.append(tree.item(child)["values"])
    if not data:
        messagebox.showwarning("Warning", "No data to export!")
        return
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", 'B', 16)
    pdf.cell(200, 10, txt="Attendance Report", ln=True, align='C')
    pdf.ln(10)
    pdf.set_font("Arial", 'B', 12)
    pdf.set_fill_color(200, 220, 255)
    headers = ["Name", "Date", "Time"]
    for header in headers:
        pdf.cell(60, 10, header, 1, 0, 'C', 1)
    pdf.ln()
    pdf.set_font("Arial", '', 11)
    for row in data:
        pdf.cell(60, 10, str(row[0]), 1)
        pdf.cell(60, 10, str(row[1]), 1)
        pdf.cell(60, 10, str(row[2]), 1)
        pdf.ln()
    file_name = f"Report_{datetime.now().strftime('%H%M%S')}.pdf"
    pdf.output(file_name)
    messagebox.showinfo("PDF Exported", f"Saved as {file_name}")

def open_report():
    report_window = tk.Toplevel(root)
    report_window.title("Attendance Report")
    report_window.geometry("800x550")

    filter_frame = tk.Frame(report_window, padx=10, pady=10)
    filter_frame.pack(fill='x')
    
    tk.Label(filter_frame, text="Filter by Date:").pack(side='left')
    date_query = tk.Entry(filter_frame, width=15)
    date_query.pack(side='left', padx=10)

    tree_frame = tk.Frame(report_window)
    tree_frame.pack(expand=True, fill='both', padx=10, pady=10)
    
    cols = ("Name", "Date", "Time", "Image Path")
    tree = ttk.Treeview(tree_frame, columns=cols, show='headings')
    for col in cols:
        tree.heading(col, text=col)
        tree.column(col, width=120)
    tree.pack(side='left', expand=True, fill='both')

    sb = ttk.Scrollbar(tree_frame, orient="vertical", command=tree.yview)
    tree.configure(yscroll=sb.set)
    sb.pack(side='right', fill='y')

    def load_data(filter_val=""):
        for i in tree.get_children(): tree.delete(i)
        try:
            df = pd.read_excel(EXCEL_FILE, engine='openpyxl')
            if filter_val:
                df = df[df['Date'].astype(str).str.contains(filter_val)]
            for _, row in df.iterrows():
                tree.insert("", "end", values=list(row))
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load: {e}")

    # --- Re-adding the Double Click Functionality ---
    def on_row_double_click(event):
        selected = tree.selection()
        if not selected: return
        img_p = tree.item(selected[0], "values")[3]
        if os.path.exists(img_p):
            view_img = cv2.imread(img_p)
            cv2.imshow(f"Preview: {tree.item(selected[0], 'values')[0]}", view_img)
        else:
            messagebox.showerror("Error", "Image file not found.")

    # Attach the event to the tree
    tree.bind("<Double-1>", on_row_double_click)

    # Buttons
    tk.Button(filter_frame, text="Search", bg="#f1c40f", 
              command=lambda: load_data(date_query.get())).pack(side='left', padx=5)
    tk.Button(filter_frame, text="Show All", 
              command=lambda: load_data("")).pack(side='left', padx=5)
    tk.Button(filter_frame, text="Export PDF", bg="#e74c3c", fg="white",
              command=lambda: export_to_pdf(tree)).pack(side='right', padx=5)

    tk.Label(report_window, text="* Double-click a row to view the photo", 
             font=("Arial", 8, "italic")).pack(pady=5)

    load_data()

# ---------- MAIN GUI ----------
root = tk.Tk()
root.title("Face Attendance System")
root.geometry("350x300")

tk.Label(root, text="Student/Staff Name:", font=("Arial", 10, "bold")).pack(pady=15)
name_entry = tk.Entry(root, width=25, font=("Arial", 12))
name_entry.pack(pady=5)

tk.Button(root, text="Mark Attendance", bg="#2ecc71", fg="white", font=("Arial", 10, "bold"),
          height=2, width=22, command=mark_attendance).pack(pady=15)

tk.Button(root, text="View Attendance Report", bg="#3498db", fg="white", font=("Arial", 10, "bold"),
          height=2, width=22, command=open_report).pack(pady=5)

def on_close():
    if cap.isOpened(): cap.release()
    cv2.destroyAllWindows()
    root.destroy()

root.protocol("WM_DELETE_WINDOW", on_close)
root.after(0, camera_loop)
root.mainloop()
