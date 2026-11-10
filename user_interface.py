
import tkinter as tk
from tkinter import filedialog, messagebox
from pathlib import Path
import shutil

# Project folders
BASE_DIR = Path(__file__).resolve().parent
INPUT_DIR = BASE_DIR / "inputs"
INPUT_DIR.mkdir(exist_ok=True)

selected_file = None
output_folder = None


def select_excel():
    global selected_file

    file_path = filedialog.askopenfilename(
        title="Select Excel File",
        filetypes=[
            ("Excel Files", "*.xlsx *.xls")
        ]
    )

    if file_path:
        selected_file = Path(file_path)
        file_label.config(text=selected_file.name)


def select_output_folder():
    global output_folder

    folder = filedialog.askdirectory(
        title="Choose Output Folder"
    )

    if folder:
        output_folder = Path(folder)
        folder_label.config(text=str(output_folder))


def analyze_excel():
    if selected_file is None:
        messagebox.showwarning(
            "Missing File",
            "Please select an Excel file."
        )
        return

    if output_folder is None:
        messagebox.showwarning(
            "Missing Folder",
            "Please select an output folder."
        )
        return

    try:
        # Copy selected file into the project input folder
        safe_input = INPUT_DIR / selected_file.name
        shutil.copy2(selected_file, safe_input)

        # Import your existing analysis function
        from data_tools import analyze_file

        status_label.config(text="Analyzing...")
        root.update_idletasks()

        # Run the existing analysis function
        result = analyze_file(safe_input.name)

        # Save returned result
        report_path = output_folder / "analysis_report.txt"

        report_path.write_text(
            str(result),
            encoding="utf-8"
        )

        status_label.config(text="Analysis completed!")

        messagebox.showinfo(
            "Success",
            f"Report saved at:\n{report_path}"
        )

    except Exception as error:
        status_label.config(text="Analysis failed")

        messagebox.showerror(
            "Analysis Error",
            str(error)
        )


# Create application window
root = tk.Tk()
root.title("Coding & Data Analysis Agent")
root.geometry("600x400")
root.resizable(False, False)

title = tk.Label(
    root,
    text="Coding & Data Analysis Agent",
    font=("Arial", 18, "bold")
)
title.pack(pady=20)

tk.Button(
    root,
    text="Select Excel File",
    command=select_excel,
    width=25
).pack(pady=8)

file_label = tk.Label(root, text="No file selected")
file_label.pack()

tk.Button(
    root,
    text="Choose Output Folder",
    command=select_output_folder,
    width=25
).pack(pady=8)

folder_label = tk.Label(
    root,
    text="No folder selected",
    wraplength=500
)
folder_label.pack(pady=5)

tk.Button(
    root,
    text="Analyze Excel",
    command=analyze_excel,
    bg="gray",
    fg="white",
    width=25,
    height=2
).pack(pady=20)

status_label = tk.Label(
    root,
    text="Ready",
    font=("Arial", 11)
)
status_label.pack(pady=10)

root.mainloop()
