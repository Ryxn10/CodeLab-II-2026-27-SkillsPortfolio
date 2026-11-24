import os
import tkinter as tk
from tkinter import ttk, messagebox

# =====================================================================
# CONFIGURATION & STYLING
# =====================================================================
FONT_FAMILY = "Roboto"
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FILE_PATH = os.path.join(BASE_DIR, "studentMarks.txt")

BG_MAIN = "#F4F6F9"
BG_SIDEBAR = "#1E293B"
BG_CARD = "#FFFFFF"
ACCENT_COLOR = "#2563EB"
TEXT_PRIMARY = "#0F172A"
TEXT_LIGHT = "#F8FAFC"
BORDER_COLOR = "#CBD5E1"


# =====================================================================
# DATA MODEL & FILE HANDLING
# =====================================================================
class Student:
    def __init__(self, code: int, name: str, cw1: int, cw2: int, cw3: int, exam: int):
        self.code = code
        self.name = name
        self.cw1 = cw1
        self.cw2 = cw2
        self.cw3 = cw3
        self.exam = exam

    @property
    def total_coursework(self) -> int:
        return self.cw1 + self.cw2 + self.cw3

    @property
    def total_score(self) -> int:
        return self.total_coursework + self.exam

    @property
    def percentage(self) -> float:
        return (self.total_score / 160.0) * 100.0

    @property
    def grade(self) -> str:
        pct = self.percentage
        if pct >= 70:
            return "A"
        elif pct >= 60:
            return "B"
        elif pct >= 50:
            return "C"
        elif pct >= 40:
            return "D"
        return "F"

    def to_csv_line(self) -> str:
        return f"{self.code},{self.name},{self.cw1},{self.cw2},{self.cw3},{self.exam}"


class StudentDatabase:
    def __init__(self, filepath: str):
        self.filepath = filepath
        self.students: list[Student] = []
        self._ensure_file_exists()
        self.load()

    def _ensure_file_exists(self):
        folder = os.path.dirname(self.filepath)
        if folder:
            os.makedirs(folder, exist_ok=True)
        if not os.path.exists(self.filepath):
            sample_data = (
                "5\n"
                "8439,Jake Hobbs,10,11,10,43\n"
                "2194,Amara Patel,18,19,17,84\n"
                "5301,Liam O'Connor,14,15,13,62\n"
                "6782,Sophia Chen,19,20,18,91\n"
                "3910,Marcus Vance,8,7,9,35\n"
            )
            with open(self.filepath, "w", encoding="utf-8") as f:
                f.write(sample_data)

    def load(self):
        self.students.clear()
        with open(self.filepath, "r", encoding="utf-8") as f:
            lines = [line.strip() for line in f if line.strip()]

        if not lines:
            return

        for line in lines[1:]:
            parts = [p.strip() for p in line.split(",")]
            if len(parts) == 6:
                code = int(parts[0])
                name = parts[1]
                cw1, cw2, cw3, exam = map(int, parts[2:6])
                self.students.append(Student(code, name, cw1, cw2, cw3, exam))

    def save(self):
        # TODO (Extension): Write len(self.students) on line 1,
        # followed by each student's CSV line to self.filepath.
        pass

    def find_student(self, query: str) -> Student | None:
        q = query.strip().lower()
        for s in self.students:
            if str(s.code) == q or s.name.lower() == q:
                return s
        return None


# =====================================================================
# MAIN TKINTER APPLICATION
# =====================================================================
class StudentManagerApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Student Manager (In Progress)")
        self.root.geometry("1020x660")
        self.root.minsize(920, 600)
        self.root.configure(bg=BG_MAIN)

        self.db = StudentDatabase(FILE_PATH)
        self._configure_styles()
        self._build_layout()
        self.view_all_records()

    def _configure_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TCombobox", font=(FONT_FAMILY, 10), padding=5)

    def _build_layout(self):
        # --- Left Navigation Sidebar ---
        sidebar = tk.Frame(self.root, bg=BG_SIDEBAR, width=265)
        sidebar.pack(side=tk.LEFT, fill=tk.Y)
        sidebar.pack_propagate(False)

        tk.Label(
            sidebar,
            text="STUDENT MANAGER",
            font=(FONT_FAMILY, 15, "bold"),
            bg=BG_SIDEBAR,
            fg=TEXT_LIGHT,
            pady=20,
        ).pack(fill=tk.X, padx=16)

        tk.Label(
            sidebar,
            text="CORE MENU",
            font=(FONT_FAMILY, 9, "bold"),
            bg=BG_SIDEBAR,
            fg="#94A3B8",
            anchor="w",
        ).pack(fill=tk.X, padx=20, pady=(4, 4))

        core_buttons = [
            ("1. View All Student Records", self.view_all_records),
            ("2. View Individual Record", self.open_individual_dialog),
            ("3. Highest Overall Score", self.show_highest_score),
            ("4. Lowest Overall Score (TODO)", self.show_lowest_score),
        ]

        for label, cmd in core_buttons:
            self._create_menu_button(sidebar, label, cmd)

        tk.Frame(sidebar, bg="#334155", height=1).pack(fill=tk.X, padx=20, pady=14)

        tk.Label(
            sidebar,
            text="EXTENSION OPTIONS",
            font=(FONT_FAMILY, 9, "bold"),
            bg=BG_SIDEBAR,
            fg="#94A3B8",
            anchor="w",
        ).pack(fill=tk.X, padx=20, pady=(0, 4))

        ext_buttons = [
            ("5. Sort Records (TODO)", self.open_sort_dialog),
            ("6. Add Record (TODO)", self.open_add_dialog),
            ("7. Delete Record (TODO)", self.open_delete_dialog),
            ("8. Update Record (TODO)", self.open_update_dialog),
        ]

        for label, cmd in ext_buttons:
            self._create_menu_button(sidebar, label, cmd)

        # --- Right Main Content Area ---
        main_area = tk.Frame(self.root, bg=BG_MAIN)
        main_area.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=24, pady=20)

        header_frame = tk.Frame(main_area, bg=BG_MAIN)
        header_frame.pack(fill=tk.X, pady=(0, 12))

        self.header_title = tk.Label(
            header_frame,
            text="All Student Records",
            font=(FONT_FAMILY, 18, "bold"),
            bg=BG_MAIN,
            fg=TEXT_PRIMARY,
        )
        self.header_title.pack(side=tk.LEFT)

        self.status_badge = tk.Label(
            header_frame,
            text=f"Total Students: {len(self.db.students)}",
            font=(FONT_FAMILY, 10, "bold"),
            bg="#DBEAFE",
            fg=ACCENT_COLOR,
            padx=12,
            pady=4,
        )
        self.status_badge.pack(side=tk.RIGHT)

        output_card = tk.Frame(
            main_area,
            bg=BG_CARD,
            highlightbackground=BORDER_COLOR,
            highlightthickness=1,
        )
        output_card.pack(fill=tk.BOTH, expand=True)

        scrollbar = tk.Scrollbar(output_card)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.output_text = tk.Text(
            output_card,
            font=(FONT_FAMILY, 11),
            bg=BG_CARD,
            fg=TEXT_PRIMARY,
            relief=tk.FLAT,
            padx=20,
            pady=16,
            wrap=tk.WORD,
            yscrollcommand=scrollbar.set,
            state=tk.DISABLED,
        )
        self.output_text.pack(fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.output_text.yview)

        self.output_text.tag_configure("heading", font=(FONT_FAMILY, 12, "bold"), foreground=ACCENT_COLOR)
        self.output_text.tag_configure("bold", font=(FONT_FAMILY, 11, "bold"), foreground=TEXT_PRIMARY)
        self.output_text.tag_configure("summary", font=(FONT_FAMILY, 11, "bold"), foreground="#047857")
        self.output_text.tag_configure("divider", foreground="#94A3B8")

    def _create_menu_button(self, parent: tk.Frame, text: str, command):
        btn = tk.Button(
            parent,
            text=text,
            font=(FONT_FAMILY, 10),
            bg=BG_SIDEBAR,
            fg=TEXT_LIGHT,
            activebackground=ACCENT_COLOR,
            activeforeground=TEXT_LIGHT,
            relief=tk.FLAT,
            anchor="w",
            padx=20,
            pady=10,
            cursor="hand2",
            command=command,
        )
        btn.pack(fill=tk.X, pady=1)
        btn.bind("<Enter>", lambda e: btn.configure(bg="#334155"))
        btn.bind("<Leave>", lambda e: btn.configure(bg=BG_SIDEBAR))

    # =================================================================
    # OUTPUT FORMATTING HELPERS (IMPLEMENTED)
    # =================================================================
    def _update_badge(self):
        self.status_badge.configure(text=f"Total Students: {len(self.db.students)}")

    def _render_records(self, title: str, students: list[Student], include_summary: bool = False):
        self.header_title.configure(text=title)
        self._update_badge()

        self.output_text.configure(state=tk.NORMAL)
        self.output_text.delete("1.0", tk.END)

        if not students:
            self.output_text.insert(tk.END, "No student records found.\n")
            self.output_text.configure(state=tk.DISABLED)
            return

        for idx, s in enumerate(students, start=1):
            self.output_text.insert(tk.END, f"{s.name} ", "heading")
            self.output_text.insert(tk.END, f"(Student Number: {s.code})\n", "bold")
            self.output_text.insert(
                tk.END,
                f"  • Total Coursework Mark:  {s.total_coursework} / 60  "
                f"(CW1: {s.cw1}, CW2: {s.cw2}, CW3: {s.cw3})\n"
                f"  • Examination Mark:       {s.exam} / 100\n"
                f"  • Overall Percentage:     {s.percentage:.2f}%\n"
                f"  • Student Grade:          {s.grade}\n",
            )
            if idx < len(students):
                self.output_text.insert(tk.END, "-" * 68 + "\n", "divider")

        if include_summary:
            avg_pct = sum(s.percentage for s in students) / len(students)
            self.output_text.insert(tk.END, "\n" + "=" * 68 + "\n", "divider")
            self.output_text.insert(tk.END, "CLASS SUMMARY\n", "summary")
            self.output_text.insert(
                tk.END,
                f"  • Number of Students in Class:  {len(students)}\n"
                f"  • Average Percentage Mark:      {avg_pct:.2f}%\n",
                "bold",
            )

        self.output_text.configure(state=tk.DISABLED)

    # =================================================================
    # MENU ITEM 1: VIEW ALL STUDENT RECORDS (IMPLEMENTED)
    # =================================================================
    def view_all_records(self):
        self.db.load()
        self._render_records("All Student Records", self.db.students, include_summary=True)

    # =================================================================
    # MENU ITEM 2: VIEW INDIVIDUAL STUDENT RECORD (IMPLEMENTED)
    # =================================================================
    def open_individual_dialog(self):
        if not self.db.students:
            messagebox.showinfo("No Records", "There are no student records available.")
            return

        dialog = self._create_modal("View Individual Student Record", "400x210")

        tk.Label(
            dialog,
            text="Select a student or enter Name / Student Number:",
            font=(FONT_FAMILY, 10, "bold"),
            bg=BG_CARD,
            fg=TEXT_PRIMARY,
        ).pack(anchor="w", padx=20, pady=(18, 6))

        options = [f"{s.code} - {s.name}" for s in self.db.students]
        combo = ttk.Combobox(dialog, values=options, font=(FONT_FAMILY, 10))
        combo.pack(fill=tk.X, padx=20, pady=4)
        combo.set(options[0])

        def on_view():
            raw = combo.get().strip()
            query = raw.split(" - ")[0].strip() if " - " in raw else raw
            student = self.db.find_student(query)
            if not student:
                messagebox.showerror("Not Found", f"No student matched '{raw}'.", parent=dialog)
                return
            self._render_records(f"Student Record: {student.name}", [student], include_summary=False)
            dialog.destroy()

        tk.Button(
            dialog,
            text="View Record",
            font=(FONT_FAMILY, 10, "bold"),
            bg=ACCENT_COLOR,
            fg=TEXT_LIGHT,
            relief=tk.FLAT,
            padx=16,
            pady=8,
            cursor="hand2",
            command=on_view,
        ).pack(pady=18)

    # =================================================================
    # MENU ITEM 3: HIGHEST OVERALL SCORE (IMPLEMENTED)
    # =================================================================
    def show_highest_score(self):
        if not self.db.students:
            messagebox.showinfo("No Records", "There are no student records available.")
            return
        highest = max(self.db.students, key=lambda s: s.total_score)
        self._render_records("Highest Overall Score", [highest], include_summary=False)

    # =================================================================
    # REMAINING FEATURES (NOT YET IMPLEMENTED)
    # =================================================================
    def show_lowest_score(self):
        # TODO (Menu Item 4): Find student with lowest total_score using min()
        # and display with self._render_records(...)
        messagebox.showinfo("Not Implemented", "Menu Item 4 (Lowest Overall Score) is still to be implemented.")

    def open_sort_dialog(self):
        # TODO (Menu Item 5): Build dialog to choose ascending/descending order,
        # sort self.db.students, and call self._render_records(...)
        messagebox.showinfo("Not Implemented", "Menu Item 5 (Sort Student Records) is still to be implemented.")

    def open_add_dialog(self):
        # TODO (Menu Item 6): Build input form for code, name, cw1-3, exam,
        # validate ranges, append Student to self.db.students, and call self.db.save()
        messagebox.showinfo("Not Implemented", "Menu Item 6 (Add Student Record) is still to be implemented.")

    def open_delete_dialog(self):
        # TODO (Menu Item 7): Select student by name/code, remove from self.db.students,
        # and call self.db.save()
        messagebox.showinfo("Not Implemented", "Menu Item 7 (Delete Student Record) is still to be implemented.")

    def open_update_dialog(self):
        # TODO (Menu Item 8): Select student by name/code, edit their fields,
        # and call self.db.save()
        messagebox.showinfo("Not Implemented", "Menu Item 8 (Update Student Record) is still to be implemented.")

    # =================================================================
    # MODAL HELPER
    # =================================================================
    def _create_modal(self, title: str, geometry: str) -> tk.Toplevel:
        modal = tk.Toplevel(self.root)
        modal.title(title)
        modal.geometry(geometry)
        modal.configure(bg=BG_CARD)
        modal.resizable(False, False)
        modal.transient(self.root)
        modal.grab_set()
        return modal


if __name__ == "__main__":
    root = tk.Tk()
    app = StudentManagerApp(root)
    root.mainloop()