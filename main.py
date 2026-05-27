# =========================================================
# CROP YIELD MONITORING AND FORECAST SYSTEM
# =========================================================

import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
from datetime import datetime

# =========================================================
# FILE
# =========================================================

FILE_NAME = "crop_data.json"
records = []

# =========================================================
# MAIN WINDOW
# =========================================================

root = tk.Tk()
root.title("Crop Yield Monitoring and Forecast System for Tanay Rizal")
root.geometry("1450x820")
root.configure(bg="#f1f5f9")

# =========================================================
# STYLE
# =========================================================

style = ttk.Style()
style.theme_use("clam")

style.configure(
    "Treeview",
    background="white",
    fieldbackground="white",
    rowheight=32,
    font=("Segoe UI", 10)
)

style.configure(
    "Treeview.Heading",
    background="#166534",
    foreground="white",
    font=("Segoe UI", 10, "bold")
)

# =========================================================
# STATUS BAR
# =========================================================

status = tk.Label(
    root,
    text="Ready",
    bd=1,
    relief=tk.SUNKEN,
    anchor="w",
    font=("Segoe UI", 10),
    bg="white"
)
status.pack(side="bottom", fill="x")


def set_status(msg):
    status.config(text=msg)


# =========================================================
# SIDEBAR
# =========================================================

sidebar = tk.Frame(
    root,
    bg="#065f46",
    width=240
)
sidebar.pack(side="left", fill="y")

# =========================================================
# LOGO
# =========================================================

tk.Label(
    sidebar,
    text="🌱",
    font=("Segoe UI Emoji", 55),
    bg="#065f46",
    fg="#a3e635"
).pack(pady=(25, 0))

tk.Label(
    sidebar,
    text="TANAY RIZAL",
    font=("Segoe UI", 24, "bold"),
    bg="#065f46",
    fg="white"
).pack()

tk.Label(
    sidebar,
    text="CROP SYSTEM",
    font=("Segoe UI", 16),
    bg="#065f46",
    fg="white"
).pack(pady=(0, 30))

# =========================================================
# MAIN AREA
# =========================================================

main = tk.Frame(
    root,
    bg="#f1f5f9"
)
main.pack(side="right", fill="both", expand=True)

# =========================================================
# HEADER
# =========================================================

header = tk.Frame(main, bg="#f1f5f9")
header.pack(fill="x", padx=20, pady=20)

tk.Label(
    header,
    text="🌱 CROP YIELD DASHBOARD",
    font=("Segoe UI", 30, "bold"),
    fg="#166534",
    bg="#f1f5f9"
).pack(side="left")

# =========================================================
# DATE
# =========================================================

entry_date = tk.Entry(
    header,
    font=("Segoe UI", 12),
    width=16,
    justify="center"
)
entry_date.pack(side="right", padx=10)
entry_date.insert(
    0,
    datetime.now().strftime("%B %d, %Y")
)

# =========================================================
# CARDS
# =========================================================

cards = tk.Frame(main, bg="#f1f5f9")
cards.pack(fill="x", padx=20)


def create_card(parent, title, color):
    frame = tk.Frame(
        parent,
        bg="white",
        bd=1,
        relief="solid",
        padx=30,
        pady=20
    )
    frame.pack(side="left", padx=10)

    tk.Label(
        frame,
        text=title,
        font=("Segoe UI", 12, "bold"),
        fg=color,
        bg="white"
    ).pack(anchor="w")

    value = tk.Label(
        frame,
        text="0",
        font=("Segoe UI", 28, "bold"),
        bg="white"
    )
    value.pack(anchor="w")
    return value


lbl_total = create_card(cards, "TOTAL RECORDS", "#16a34a")
lbl_avg = create_card(cards, "AVERAGE YIELD", "#2563eb")
lbl_forecast = create_card(cards, "FORECAST", "#9333ea")


# =========================================================
# FUNCTIONS
# =========================================================

def refresh_cards():
    lbl_total.config(text=str(len(records)))
    if records:
        avg = sum(r["yield"] for r in records) / len(records)
        lbl_avg.config(text=f"{avg:.2f}")
    else:
        lbl_avg.config(text="0.00")


def refresh_table():
    for row in table.get_children():
        table.delete(row)

    for r in records:
        table.insert(
            "",
            "end",
            values=(
                r["farmer"],
                r["barangay"],
                r["crop"],
                r["area"],
                r["yield"],
                r["yield_per_hectare"],
                r["year"]
            )
        )


def clear_fields():
    entry_farmer.set("")
    entry_barangay.set("")
    entry_crop.set("")
    entry_area.delete(0, tk.END)
    entry_yield.delete(0, tk.END)


def add_record():
    farmer = entry_farmer.get().strip()
    barangay = entry_barangay.get().strip()
    crop = entry_crop.get().strip()

    # Automatically extracts current year dynamically (e.g., 2026)
    current_year = datetime.now().strftime("%Y")

    # Validation
    if farmer == "":
        messagebox.showerror("Error", "Please select a farmer name.")
        return
    if barangay == "":
        messagebox.showerror("Error", "Please select a barangay.")
        return
    if crop == "":
        messagebox.showerror("Error", "Please select a crop.")
        return

    try:
        area = float(entry_area.get())
        if area <= 0:
            messagebox.showerror("Error", "Area must be greater than 0.")
            return
    except ValueError:
        messagebox.showerror("Error", "Area must be a valid number.")
        return

    try:
        yield_amt = float(entry_yield.get())
        if yield_amt <= 0:
            messagebox.showerror("Error", "Yield must be greater than 0.")
            return
    except ValueError:
        messagebox.showerror("Error", "Yield must be a valid number.")
        return

    record = {
        "farmer": farmer,
        "barangay": barangay,
        "crop": crop,
        "area": area,
        "yield": yield_amt,
        "yield_per_hectare": round(yield_amt / area, 2),
        "year": current_year
    }

    records.append(record)
    refresh_table()
    refresh_cards()
    clear_fields()

    set_status("Record added successfully.")
    messagebox.showinfo("Success", "Crop record added successfully.")


# =========================================================
# SAFE HISTORICAL SAVE & MERGE
# =========================================================

def save_data():
    """Reads existing historical file data, merges it with current entries cleanly, and saves."""
    global records
    file_records = []

    if os.path.exists(FILE_NAME):
        try:
            with open(FILE_NAME, "r") as f:
                file_records = json.load(f)
        except Exception:
            file_records = []

    for current_rec in records:
        if current_rec not in file_records:
            file_records.append(current_rec)

    try:
        with open(FILE_NAME, "w") as file:
            json.dump(file_records, file, indent=4)

        records = file_records
        refresh_cards()
        set_status("Data saved safely with history.")
        messagebox.showinfo("Success", "Data saved successfully without overwriting history!")
    except Exception as e:
        messagebox.showerror("Error", f"Could not save data: {str(e)}")


# =========================================================
# LOAD
# =========================================================

def load_data():
    global records
    try:
        if os.path.exists(FILE_NAME):
            with open(FILE_NAME, "r") as file:
                records = json.load(file)

            refresh_table()
            refresh_cards()
            set_status("Data loaded successfully.")
            messagebox.showinfo("Success", "Data loaded successfully!")
        else:
            set_status("No saved data found.")
            messagebox.showwarning("Warning", "No saved data found.")
    except Exception as e:
        set_status("Error loading data.")
        messagebox.showerror("Error", f"Could not load data: {str(e)}")


# =========================================================
# METRICS & REPORTS
# =========================================================

def compute_average():
    if not records:
        messagebox.showwarning("Warning", "No records available.")
        return

    total = sum(r["yield"] for r in records)
    average = total / len(records)
    lbl_avg.config(text=f"{average:.2f}")
    set_status("Average yield computed.")


def forecast():
    crop_name = entry_forecast.get().lower().strip()
    if crop_name == "":
        messagebox.showwarning("Warning", "Please enter crop name.")
        return

    data = [r["yield"] for r in records if r["crop"].lower() == crop_name]

    if data:
        result = (sum(data) / len(data)) * 1.05
        lbl_forecast.config(text=f"{result:.2f}")
        messagebox.showinfo("Forecast Result", f"Estimated forecast yield for {crop_name.title()}: {result:.2f} kg")
    else:
        messagebox.showwarning("Warning", f"No historical data found for '{crop_name}'.")


def show_report():
    if not records:
        messagebox.showwarning("Report", "No records available.")
        return

    total_records = len(records)
    total_yield = sum(r["yield"] for r in records)
    average = total_yield / total_records

    report = f"CROP YIELD REPORT\n\nTotal Records : {total_records}\nTotal Yield : {total_yield:.2f} kg\nAverage Yield : {average:.2f} kg\n\nStatus :\nSystem is functioning properly."
    messagebox.showinfo("Crop Report", report)


def show_about():
    about_text = "=====================================\n                              ABOUT THE SYSTEM\n=====================================\n\nCrop Yield Monitoring and Forecast System\nfor Tanay Rizal\n\nSystem Description:\nThis system is designed to help monitor,\nrecord, organize, and forecast agricultural\ncrop yield data in Tanay Rizal.\n\nPurpose:\nThe system aims to improve agricultural\ndata management by providing a digital\nplatform for recording crop production\nand forecasting future yields.\n\nDeveloped By:\nBS Information Technology Students\n\nSystem Version:\nVersion 1.0.0"
    messagebox.showinfo("About System", about_text)


# =========================================================
# FORM LAYOUT
# =========================================================

form = tk.LabelFrame(
    main,
    text="ADD CROP RECORD",
    font=("Segoe UI", 15, "bold"),
    bg="white",
    padx=20,
    pady=20
)
form.pack(fill="x", padx=20, pady=20)

# Input Row 1
tk.Label(form, text="Farmer Name", bg="white").grid(row=0, column=0, sticky="w")
entry_farmer = ttk.Combobox(
    form,
    width=28,
    state="readonly",
    values=["Juan Dela Cruz", "Maria Santos", "Pedro Penduko", "Antonio Luna", "Elena Reyes"]
)
entry_farmer.grid(row=1, column=0, padx=10, pady=10)

tk.Label(form, text="Barangay", bg="white").grid(row=0, column=1, sticky="w")
entry_barangay = ttk.Combobox(
    form,
    width=28,
    state="readonly",
    values=["Cayabu", "Cuyambay", "Daraitan", "Katipunan-Bayan", "Kaybuto (Poblacion)", "Laiban", "Madilay-dilay",
            "Mag-Ampon (Poblacion)", "Mamuyao", "Pinagkamaligan (Poblacion)", "Plaza Aldea", "Sampaloc", "San Andres",
            "San Isidro", "Santa Inez", "Tabing Ilog", "Tandang Kutyo", "Tinucan", "Wawa", "Munting Bayan"]
)
entry_barangay.grid(row=1, column=1, padx=10)

tk.Label(form, text="Crop", bg="white").grid(row=0, column=2, sticky="w")
entry_crop = ttk.Combobox(
    form,
    width=28,
    state="readonly",
    values=["Mais", "Palay", "Okra", "Talong", "Sibuyas", "Bawang", "Kamatis"]
)
entry_crop.grid(row=1, column=2, padx=10)

tk.Label(form, text="Area (Hectares)", bg="white").grid(row=0, column=3, sticky="w")
entry_area = tk.Entry(form, width=30)
entry_area.grid(row=1, column=3, padx=10)

# Input Row 2
tk.Label(form, text="Yield (kg)", bg="white").grid(row=2, column=0, sticky="w")
entry_yield = tk.Entry(form, width=30)
entry_yield.grid(row=3, column=0, padx=10, pady=10)

# Action Buttons (Shifted to column 1 to align cleanly since Year field is now automated away)
button_frame = tk.Frame(form, bg="white")
button_frame.grid(row=3, column=1, columnspan=3, sticky="w", padx=10)

tk.Button(button_frame, text="Add Record", bg="#16a34a", fg="white", width=15, font=("Segoe UI", 10, "bold"),
          command=add_record).grid(row=0, column=0, padx=5)
tk.Button(button_frame, text="Save Data", bg="#2563eb", fg="white", width=15, font=("Segoe UI", 10, "bold"),
          command=save_data).grid(row=0, column=1, padx=5)
tk.Button(button_frame, text="Load Data", bg="#f59e0b", fg="white", width=15, font=("Segoe UI", 10, "bold"),
          command=load_data).grid(row=0, column=2, padx=5)
tk.Button(button_frame, text="Average Yield", bg="#9333ea", fg="white", width=15, font=("Segoe UI", 10, "bold"),
          command=compute_average).grid(row=0, column=3, padx=5)

# =========================================================
# FORECAST FRAME
# =========================================================

forecast_frame = tk.LabelFrame(
    main,
    text="CROP FORECAST",
    font=("Segoe UI", 15, "bold"),
    bg="white",
    padx=20,
    pady=20
)
forecast_frame.pack(fill="x", padx=20)

tk.Label(forecast_frame, text="Enter crop name", bg="white").grid(row=0, column=0)
entry_forecast = tk.Entry(forecast_frame, width=30)
entry_forecast.grid(row=0, column=1, padx=10)

tk.Button(forecast_frame, text="Forecast", bg="#e91e63", fg="white", width=15, font=("Segoe UI", 10, "bold"),
          command=forecast).grid(row=0, column=2)

# =========================================================
# TABLE VIEW
# =========================================================

table_frame = tk.LabelFrame(
    main,
    text="CROP RECORDS",
    font=("Segoe UI", 15, "bold"),
    bg="white",
    padx=10,
    pady=10
)
table_frame.pack(fill="both", expand=True, padx=20, pady=20)

columns = ("Farmer", "Barangay", "Crop", "Area", "Yield", "Yield/Ha", "Year")
table = ttk.Treeview(table_frame, columns=columns, show="headings")

for col in columns:
    table.heading(col, text=col)
    table.column(col, width=150, anchor="center")

table.pack(side="left", fill="both", expand=True)

scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=table.yview)
table.configure(yscroll=scrollbar.set)
scrollbar.pack(side="right", fill="y")

# =========================================================
# SIDEBAR BUTTONS
# =========================================================

menu_buttons = [
    ("Dashboard", lambda: messagebox.showinfo("Dashboard", "You are currently viewing the dashboard.")),
    ("Report", show_report),
    ("About", show_about)
]

for text, command in menu_buttons:
    btn = tk.Button(
        sidebar,
        text=text,
        bg="#065f46",
        fg="white",
        activebackground="#16a34a",
        activeforeground="white",
        bd=0,
        anchor="w",
        padx=20,
        pady=12,
        font=("Segoe UI", 14),
        command=command
    )
    btn.pack(fill="x")

# =========================================================
# RUN APPLICATION
# =========================================================
root.mainloop()