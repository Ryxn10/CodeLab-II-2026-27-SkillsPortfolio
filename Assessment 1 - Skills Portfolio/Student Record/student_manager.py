from tkinter import *
from tkinter import ttk, messagebox
import os

#Initializing main window
root = Tk()
root.title("Student Manager")
root.geometry("960x620")
root.config(bg="#F4F6F9")

#Filepath for studentMarks.txt
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FILE_PATH = os.path.join(BASE_DIR, "studentMarks.txt")

#Styling constants to use later on 
FONT_FAMILY = "Roboto"
BG_MAIN = "#F4F6F9"
BG_SIDE = "#1E293B"
BG_CARD = "#FFFFFF"
ACCENT_COLOR = "#2563EB"
TEXT_PRIMARY = "#0F172A"
TEXT_LIGHT = "#F8FAFC"
BORDER_COLOR = "#CBD5E1"

#Global list of student records
students = []

#Function to load student records from studentMarks.txt
def loadStudents():
    loaded = []
    if not os.path.exists(FILE_PATH):
        messagebox.showerror("File Not Found", f"Could not find studentMarks.txt at:\n{FILE_PATH}")
        return loaded
    try:
        with open(FILE_PATH, "r") as file:
            lines = [line.strip() for line in file if line.strip()]

            #Line 1 holds total count, where as subsequent liens hold student records
            for line in lines[1:]:
                parts = [p.strip() for p in line.split(",")]
                if len(parts) == 6:
                    loaded.append({
                        "code": int(parts[0]),
                        "name": parts[1],
                        "cw1": int(parts[2]),
                        "cw2": int(parts[3]),
                        "cw3": int(parts[4]),
                        "exam": int(parts[5])
                    })
    except (ValueError, OSError) as err:
        messagebox.showerror("Load Error", f"Could not read studentMarks.txt:\n{err}")

    return loaded

#Function to calculate total coursework, overall score, percentage, and grade
def calculateStats(student):
    cw_total = student["cw1"] + student["cw2"] + student["cw3"]
    overall_total = cw_total + student["exam"]
    percentage = (overall_total / 160.0) * 100.0

    if percentage >= 70:
        grade = "A"
    elif percentage >= 60:
        grade = "B"
    elif percentage >= 50:
        grade = "C"
    elif percentage >= 40:
        grade = "D"
    else:
        grade = "F"
    
    return cw_total, overall_total, percentage, grade

#Function to find a student by exact student number or name 
def findStudent(query):
    clean = query.strip().lower()
    if not clean:
        return None
    for s in students:
        if str(s["code"]) == clean or s["name"].lower() == clean:
            return s
    for s in students:
            if clean in s["name"].lower():
                return s
    return None


#Function to  dispay output
def renderRecords(title, record_list, include_summary=False):
    header_title.config(text=title)
    status_badge.config(text=f"Total Students: {len(students)}")

    output_text.config(state=NORMAL)
    output_text.delete("1.0", END)

    if not record_list:
        output_text.insert(END, "No student records found.\n")
        output_text.config(state=DISABLED)
        return
    
    for idx, s in enumerate(record_list, start=1):
        cw_total, _, percentage, grade = calculateStats(s)

        output_text.insert(END, f"{s['name']} ", "heading")
        output_text.insert(END, f"(Student Number: {s['code']})\n", "bold")
        output_text.insert(END,
            f"- Total Coursework Mark: {cw_total} / 60 "
            f"(CW1: {s['cw1']}, CW2: {s['cw2']}, CW3: {s['cw3']})\n"
            f"- Examination Mark:       {s['exam']} / 100\n"
            f"- Overall Percentage:     {percentage:.2f}%\n"
            f"- Student Grade:          {grade}\n"
        )
        if idx < len(record_list):
            output_text.insert(END, "-" * 66 + "\n", "divider")

    if include_summary:
        avg_pct = sum(calculateStats(s)[2] for s in record_list) / len(record_list)
        output_text.insert(END, "\n" + "=" * 66 + "\n", "divider")
        output_text.insert(END, "CLASS SUMMARY\n", "summary")
        output_text.insert(END,
            f"- Number of Students in Class:    {len(record_list)}\n"
            f"- Average Percentage Mark:        {avg_pct:.2f}%\n",
            "bold"
        )
    output_text.config(state=DISABLED)

#Function 1. to View all student records + class summary
def viewALLRecords():
    global students
    students = loadStudents()
    renderRecords("All Student Records", students, include_summary=True)

#Function 2. View individual student record
def openIndividualsDialog():
    if not students:
        messagebox.showinfo("No Records", "There are no student records available.")
        return
    
    dialog = Toplevel(root)
    dialog.title("View Indidivual Student Record")
    dialog.geometry("410x210")
    dialog.config(bg=BG_CARD)
    dialog.resizable(False, False)
    dialog.transient(root)
    dialog.grab_set()

    Label(dialog, text="Select a student or enter Name / Student Number:", font=(FONT_FAMILY, 10, "bold"), bg=BG_CARD, fg=TEXT_PRIMARY).pack(anchor="w", padx=20, pady=(20,6))

    options = [f"{s['code']} - {s['name']}" for s in students]
    combo = ttk.Combobox(dialog, values=options, font=(FONT_FAMILY, 10))
    combo.pack(fill=X, padx=20, pady=4)
    combo.set(options[0])
    combo.focus()

    def onView():
        raw = combo.get().strip()
        query = raw.split(" - ")[0].strip() if " - " in raw else raw
        student = findStudent(query)
        if not student:
            messagebox.showerror("Not Found", f"No student matched '{raw}'.", parent=dialog)
            return
        renderRecords(f"Student Record: {student['name']}", [student], include_summary=False)
        dialog.destroy()
    
    dialog.bind("<Return>", lambda event: onView())

    Button(dialog, text="View Record", font=(FONT_FAMILY, 10, "bold"), bg=ACCENT_COLOR, fg=TEXT_LIGHT, activebackground="#1D4ED8", activeforeground=TEXT_LIGHT, relief=FLAT, padx=18, pady=8, cursor="hand2", command=onView).pack(pady=18)

#Function 3. Sow Student with highest total score
def showHighestScore():
    if not students:
        messagebox.showinfo("No Records", "There are no student records availbe.")
        return
    highest = max(students, key=lambda s: calculateStats(s)[1])
    renderRecords("Highest Overall Score", [highest], include_summary=False)

#Function 4. Show student with lowest total score
def showLowestScore():
    if not students:
        messagebox.showinfo("No Records", "There are no student records availabel")
        return
    lowest = min(students, key=lambda s: calculateStats(s)[1])
    renderRecords("Lowest Overall Score", [lowest], include_summary=False)


#Designing UI Layout
style = ttk.Style()
style.theme_use("clam")
style.configure("TCombobox", font=(FONT_FAMILY, 10), padding=5)

#Navigation bar ( left )
sidebar = Frame(root, bg=BG_SIDE, width=265)
sidebar.pack(side=LEFT, fill=Y)
sidebar.pack_propagate(False)

Label(sidebar, text="STUDENT MANAGER", font=(FONT_FAMILY, 15, "bold"), bg=BG_SIDE, fg=TEXT_LIGHT, pady=22).pack(fill=X, padx=16)

Label(sidebar, text="MENU OPTIONS", font=(FONT_FAMILY, 9, "bold"), bg=BG_SIDE, fg="#94A3B8", anchor="w").pack(fill=X, padx=20, pady=(4, 6))

menu_items = [
    ("1. View All Student Records", viewALLRecords),
    ("2. View Individual Record", openIndividualsDialog),
    ("3. Highest Overall Score", showHighestScore),
    ("4. Lowest Overall Score", showLowestScore)
]

for label_text, cmd in menu_items:
    btn = Button(sidebar, text=label_text, font=(FONT_FAMILY, 10), bg=BG_SIDE, fg=TEXT_LIGHT, activebackground=ACCENT_COLOR, activeforeground=TEXT_LIGHT, relief=FLAT, anchor="w", padx=20, pady=11, cursor="hand2", command=cmd)
    btn.pack(fill=X, pady=2)
    btn.bind("<Enter>", lambda e, b=btn: b.config(bg="#334155"))
    btn.bind("<Leave>", lambda e, b=btn: b.config(bg=BG_SIDE))

exit_btn = Button(sidebar, text="Exit Application", font=(FONT_FAMILY, 10, "bold"), bg="#334155", fg=TEXT_LIGHT, activebackground="#B91C1C", activeforeground=TEXT_LIGHT, relief=FLAT, pady=10, cursor="hand2", command=root.destroy)
exit_btn.pack(side=BOTTOM, fill=X, padx=20, pady=20)
exit_btn.bind("<Enter>", lambda e: exit_btn.config(bg="#DC2626"))
exit_btn.bind("<Leave>", lambda e: exit_btn.config(bg="#334155"))

#Right Main Area
main_area = Frame(root, bg=BG_MAIN)
main_area.pack(side=RIGHT, fill=BOTH, expand=True, padx=24, pady=20)

header_frame = Frame(main_area, bg=BG_MAIN)
header_frame.pack(fill=X, pady=(0, 12))

header_title = Label(header_frame, text="All Student Records", font=(FONT_FAMILY, 18, "bold"), bg=BG_MAIN, fg=TEXT_PRIMARY)
header_title.pack(side=LEFT)

status_badge = Label(header_frame, text="Total Students : 0", font=(FONT_FAMILY, 10, "bold"), bg="#DBEAFE", fg=ACCENT_COLOR, padx=12, pady=4)
status_badge.pack(side=RIGHT)

output_card = Frame(main_area, bg=BG_CARD, highlightbackground=BORDER_COLOR, highlightthickness=1)
output_card.pack(fill=BOTH, expand=True)

scrollbar = Scrollbar(output_card)
scrollbar.pack(side=RIGHT, fill=Y)

output_text = Text(output_card, font=(FONT_FAMILY, 11), bg=BG_CARD, fg=TEXT_PRIMARY, relief=FLAT, padx=20, pady=16, wrap=WORD, yscrollcommand=scrollbar.set, state=DISABLED)
output_text.pack(fill=BOTH, expand=True)
scrollbar.config(command=output_text.yview)

output_text.tag_configure("heading", font=(FONT_FAMILY, 12, "bold"), foreground=ACCENT_COLOR)
output_text.tag_configure("bold", font=(FONT_FAMILY, 11, "bold"), foreground=TEXT_PRIMARY)
output_text.tag_configure("summary", font=(FONT_FAMILY, 11, "bold"), foreground="#047857")
output_text.tag_configure("divider", foreground="#94A3B8")

viewALLRecords()
root.mainloop()