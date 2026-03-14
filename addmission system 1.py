"""
╔══════════════════════════════════════════════════╗
║       STUDENT ADMISSION MANAGEMENT SYSTEM        ║
║              Built with Python + Tkinter         ║
╚══════════════════════════════════════════════════╝
Run:  python admission_system.py
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json, os, re, random, string
from datetime import datetime

# ──────────────────────────────────────────────────────
#  THEME
# ──────────────────────────────────────────────────────
BG       = "#F7F3EE"
CREAM    = "#EDE8E0"
DARK     = "#1A1A2E"
NAVY     = "#16213E"
BLUE     = "#0F3460"
GOLD     = "#C9A84C"
GOLD2    = "#E8C97A"
RED      = "#C0392B"
GREEN    = "#1E7D52"
MUTED    = "#7A7A8A"
WHITE    = "#FFFFFF"
BORDER   = "#D4CEC5"
SIDEBAR  = "#1A1A2E"

F_HEAD   = ("Palatino Linotype", 20, "bold")
F_TITLE  = ("Palatino Linotype", 13, "bold")
F_SUB    = ("Palatino Linotype", 10, "italic")
F_LABEL  = ("Courier New", 9, "bold")
F_INPUT  = ("Courier New", 10)
F_BTN    = ("Courier New", 10, "bold")
F_SMALL  = ("Courier New", 8)
F_TABLE  = ("Courier New", 9)
F_MONO   = ("Courier New", 11, "bold")

DATA_FILE = "admissions_data.json"

# ──────────────────────────────────────────────────────
#  DATA LAYER
# ──────────────────────────────────────────────────────
def load_data():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE) as f:
                return json.load(f)
        except:
            pass
    return {"students": [], "counter": 1000}

def save_data(db):
    with open(DATA_FILE, "w") as f:
        json.dump(db, f, indent=2)

def gen_id(db):
    db["counter"] += 1
    return f"ADM{db['counter']:04d}"

COURSES = [
    "B.Tech Computer Science",
    "B.Tech Electronics",
    "B.Tech Mechanical",
    "B.Tech Civil",
    "B.Sc Physics",
    "B.Sc Chemistry",
    "B.Sc Mathematics",
    "BBA Business Administration",
    "B.Com Commerce",
    "BA English Literature",
    "BA History",
    "MBA",
    "M.Tech Computer Science",
    "M.Sc Physics",
    "PhD Research",
]

CATEGORIES = ["General", "OBC", "SC", "ST", "EWS", "PH"]
GENDERS     = ["Male", "Female", "Other", "Prefer not to say"]
BLOOD_GRP   = ["A+", "A−", "B+", "B−", "AB+", "AB−", "O+", "O−", "Unknown"]
STATUSES    = ["Pending", "Approved", "Rejected", "Waitlisted", "Fee Pending"]

STATUS_COLOR = {
    "Pending":      "#F39C12",
    "Approved":     GREEN,
    "Rejected":     RED,
    "Waitlisted":   "#8E44AD",
    "Fee Pending":  "#2980B9",
}

# ──────────────────────────────────────────────────────
#  HELPER WIDGETS
# ──────────────────────────────────────────────────────
def lf(parent, label, var, row, col=0, width=22, combo=None, required=False):
    """Labeled field helper"""
    star = " *" if required else ""
    tk.Label(parent, text=label + star, font=F_LABEL,
             bg=WHITE, fg=MUTED if not required else BLUE,
             anchor="w").grid(row=row*2,   column=col, sticky="w", padx=(12,4), pady=(8,1))

    if combo:
        w = ttk.Combobox(parent, textvariable=var, values=combo,
                         font=F_INPUT, state="readonly", width=width-2)
    else:
        w = tk.Entry(parent, textvariable=var, font=F_INPUT,
                     bg=CREAM, fg=DARK, relief="flat",
                     highlightthickness=1, highlightbackground=BORDER,
                     highlightcolor=GOLD, width=width, insertbackground=GOLD)
    w.grid(row=row*2+1, column=col, sticky="ew", padx=(12,4), pady=(0,2), ipady=5)
    return w


def section_header(parent, text, color=GOLD):
    f = tk.Frame(parent, bg=WHITE)
    f.pack(fill="x", padx=0, pady=(14, 4))
    tk.Frame(f, bg=color, width=4).pack(side="left", fill="y")
    tk.Label(f, text=f"  {text}", font=F_TITLE, bg=WHITE, fg=DARK).pack(side="left", padx=4)
    tk.Frame(f, bg=BORDER, height=1).pack(side="bottom", fill="x")


# ──────────────────────────────────────────────────────
#  MAIN APP
# ──────────────────────────────────────────────────────
class AdmissionApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Student Admission Management System")
        self.configure(bg=SIDEBAR)
        self.geometry("1180x720")
        self.minsize(1000, 640)

        self.db = load_data()
        self._active_page = None
        self._selected_id = None

        self._build_layout()
        self._show_page("dashboard")
        self._center()

    def _center(self):
        self.update_idletasks()
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        w, h = self.winfo_width(), self.winfo_height()
        self.geometry(f"+{(sw-w)//2}+{(sh-h)//2}")

    # ── Layout skeleton ──────────────────────
    def _build_layout(self):
        # ── Sidebar ─────────────────────────
        self.sidebar = tk.Frame(self, bg=SIDEBAR, width=210)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        # Logo area
        logo_f = tk.Frame(self.sidebar, bg=NAVY, pady=20)
        logo_f.pack(fill="x")
        tk.Label(logo_f, text="🎓", font=("Segoe UI Emoji", 26),
                 bg=NAVY, fg=GOLD).pack()
        tk.Label(logo_f, text="ADMISSION", font=("Palatino Linotype", 12, "bold"),
                 bg=NAVY, fg=WHITE).pack()
        tk.Label(logo_f, text="MANAGEMENT SYSTEM", font=("Courier New", 7),
                 bg=NAVY, fg=MUTED).pack()

        tk.Frame(self.sidebar, bg=GOLD, height=2).pack(fill="x")

        # Nav items
        self._nav_btns = {}
        nav_items = [
            ("dashboard",  "⬛  Dashboard",   ),
            ("new",        "✚  New Admission",),
            ("records",    "☰  All Records",  ),
            ("search",     "⌕  Search",       ),
            ("status",     "✎  Update Status", ),
            ("report",     "▤  Reports",      ),
        ]
        tk.Frame(self.sidebar, bg=SIDEBAR, height=10).pack()
        for key, label in nav_items:
            btn = tk.Button(self.sidebar, text=f"  {label}",
                            font=F_BTN, bg=SIDEBAR, fg="#AAB4C8",
                            activebackground=BLUE, activeforeground=WHITE,
                            relief="flat", anchor="w", cursor="hand2",
                            padx=12, pady=10,
                            command=lambda k=key: self._show_page(k))
            btn.pack(fill="x")
            self._nav_btns[key] = btn

        # Footer
        tk.Frame(self.sidebar, bg=SIDEBAR).pack(expand=True, fill="both")
        tk.Label(self.sidebar, text=f"v1.0  •  {datetime.now().strftime('%Y')}",
                 font=F_SMALL, bg=SIDEBAR, fg=MUTED).pack(pady=8)

        # ── Main area ───────────────────────
        self.main = tk.Frame(self, bg=BG)
        self.main.pack(side="left", fill="both", expand=True)

        # Top bar
        top = tk.Frame(self.main, bg=WHITE, pady=0)
        top.pack(fill="x")
        tk.Frame(top, bg=GOLD, height=3).pack(fill="x")
        self.page_title = tk.Label(top, text="", font=F_HEAD,
                                   bg=WHITE, fg=DARK, anchor="w")
        self.page_title.pack(side="left", padx=20, pady=12)
        self.page_sub = tk.Label(top, text="", font=F_SUB,
                                 bg=WHITE, fg=MUTED, anchor="w")
        self.page_sub.pack(side="left")

        self.date_lbl = tk.Label(top,
                                 text=datetime.now().strftime("%A, %d %B %Y"),
                                 font=F_SMALL, bg=WHITE, fg=MUTED)
        self.date_lbl.pack(side="right", padx=20)

        # Content frame
        self.content = tk.Frame(self.main, bg=BG)
        self.content.pack(fill="both", expand=True, padx=0, pady=0)

    # ── Page router ──────────────────────────
    def _show_page(self, key):
        for k, b in self._nav_btns.items():
            b.configure(bg=SIDEBAR if k != key else BLUE,
                        fg="#AAB4C8" if k != key else WHITE)
        for w in self.content.winfo_children():
            w.destroy()
        self._active_page = key
        pages = {
            "dashboard": self._page_dashboard,
            "new":       self._page_new_admission,
            "records":   self._page_records,
            "search":    self._page_search,
            "status":    self._page_update_status,
            "report":    self._page_report,
        }
        titles = {
            "dashboard": ("Dashboard",       "Overview & quick stats"),
            "new":       ("New Admission",    "Register a new student"),
            "records":   ("All Records",      "Browse all admissions"),
            "search":    ("Search",           "Find by name, ID or course"),
            "status":    ("Update Status",    "Approve / reject / waitlist"),
            "report":    ("Reports",          "Analytics & export"),
        }
        t, s = titles[key]
        self.page_title.configure(text=t)
        self.page_sub.configure(text=f"  —  {s}")
        pages[key]()

    # ══════════════════════════════════════════
    #  PAGE: DASHBOARD
    # ══════════════════════════════════════════
    def _page_dashboard(self):
        f = tk.Frame(self.content, bg=BG)
        f.pack(fill="both", expand=True, padx=24, pady=18)

        students = self.db["students"]
        total    = len(students)
        approved = sum(1 for s in students if s["status"] == "Approved")
        pending  = sum(1 for s in students if s["status"] == "Pending")
        rejected = sum(1 for s in students if s["status"] == "Rejected")
        waitlist = sum(1 for s in students if s["status"] == "Waitlisted")

        # ── Stat cards ────────────────────────
        cards_f = tk.Frame(f, bg=BG)
        cards_f.pack(fill="x", pady=(0, 16))
        for i in range(5):
            cards_f.columnconfigure(i, weight=1)

        stats = [
            ("TOTAL\nAPPLICANTS", total,    BLUE,  "📋"),
            ("APPROVED",           approved, GREEN, "✅"),
            ("PENDING",            pending,  "#E67E22", "⏳"),
            ("WAITLISTED",         waitlist, "#8E44AD", "📌"),
            ("REJECTED",           rejected, RED,   "❌"),
        ]
        for i, (lbl, val, color, icon) in enumerate(stats):
            card = tk.Frame(cards_f, bg=WHITE, bd=0,
                            highlightthickness=2, highlightbackground=color)
            card.grid(row=0, column=i, sticky="nsew", padx=6, pady=4)
            tk.Frame(card, bg=color, height=4).pack(fill="x")
            tk.Label(card, text=icon, font=("Segoe UI Emoji", 18),
                     bg=WHITE).pack(pady=(10, 2))
            tk.Label(card, text=str(val), font=("Palatino Linotype", 22, "bold"),
                     bg=WHITE, fg=color).pack()
            tk.Label(card, text=lbl, font=("Courier New", 8, "bold"),
                     bg=WHITE, fg=MUTED, justify="center").pack(pady=(2, 10))

        # ── Recent admissions ─────────────────
        section_header(f, "RECENT ADMISSIONS")
        self._build_table(f, students[-10:][::-1] if students else [], compact=True)

        # ── Course distribution ───────────────
        if students:
            section_header(f, "COURSE DISTRIBUTION")
            from collections import Counter
            dist = Counter(s["course"] for s in students)
            dist_f = tk.Frame(f, bg=WHITE, highlightthickness=1,
                              highlightbackground=BORDER)
            dist_f.pack(fill="x", pady=4)
            for course, cnt in sorted(dist.items(), key=lambda x: -x[1])[:8]:
                row = tk.Frame(dist_f, bg=WHITE)
                row.pack(fill="x", padx=14, pady=3)
                tk.Label(row, text=course, font=F_SMALL, bg=WHITE,
                         fg=DARK, width=36, anchor="w").pack(side="left")
                bar_bg = tk.Frame(row, bg=BORDER, height=12, width=300)
                bar_bg.pack(side="left", padx=8)
                bar_bg.pack_propagate(False)
                pct = int(cnt / total * 280)
                tk.Frame(bar_bg, bg=GOLD, width=max(pct, 4), height=12).place(x=0, y=0)
                tk.Label(row, text=str(cnt), font=F_SMALL, bg=WHITE,
                         fg=MUTED).pack(side="left")

    # ══════════════════════════════════════════
    #  PAGE: NEW ADMISSION
    # ══════════════════════════════════════════
    def _page_new_admission(self):
        outer = tk.Frame(self.content, bg=BG)
        outer.pack(fill="both", expand=True)

        canvas = tk.Canvas(outer, bg=BG, highlightthickness=0)
        scroll = ttk.Scrollbar(outer, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        form_outer = tk.Frame(canvas, bg=BG)
        canvas.create_window((0, 0), window=form_outer, anchor="nw")
        form_outer.bind("<Configure>",
                        lambda e: canvas.configure(scrollregion=canvas.bbox("all")))

        form = tk.Frame(form_outer, bg=WHITE, bd=0,
                        highlightthickness=1, highlightbackground=BORDER)
        form.pack(fill="both", padx=24, pady=16)

        # ── Personal info ─────────────────────
        section_header(form, "PERSONAL INFORMATION")
        pi = tk.Frame(form, bg=WHITE)
        pi.pack(fill="x", padx=8)
        for i in range(3): pi.columnconfigure(i, weight=1)

        self.v_fname  = tk.StringVar()
        self.v_lname  = tk.StringVar()
        self.v_dob    = tk.StringVar()
        self.v_gender = tk.StringVar(value=GENDERS[0])
        self.v_blood  = tk.StringVar(value=BLOOD_GRP[0])
        self.v_cat    = tk.StringVar(value=CATEGORIES[0])

        lf(pi, "FIRST NAME",   self.v_fname,  0, 0, required=True)
        lf(pi, "LAST NAME",    self.v_lname,  0, 1, required=True)
        lf(pi, "DATE OF BIRTH (DD/MM/YYYY)", self.v_dob, 0, 2, required=True)
        lf(pi, "GENDER",       self.v_gender, 1, 0, combo=GENDERS)
        lf(pi, "BLOOD GROUP",  self.v_blood,  1, 1, combo=BLOOD_GRP)
        lf(pi, "CATEGORY",     self.v_cat,    1, 2, combo=CATEGORIES)

        # ── Contact info ──────────────────────
        section_header(form, "CONTACT INFORMATION")
        ci = tk.Frame(form, bg=WHITE)
        ci.pack(fill="x", padx=8)
        for i in range(3): ci.columnconfigure(i, weight=1)

        self.v_email   = tk.StringVar()
        self.v_phone   = tk.StringVar()
        self.v_address = tk.StringVar()
        self.v_city    = tk.StringVar()
        self.v_state   = tk.StringVar()
        self.v_pincode = tk.StringVar()

        lf(ci, "EMAIL ADDRESS", self.v_email,   0, 0, required=True)
        lf(ci, "PHONE NUMBER",  self.v_phone,   0, 1, required=True)
        lf(ci, "ADDRESS",       self.v_address, 0, 2)
        lf(ci, "CITY",          self.v_city,    1, 0)
        lf(ci, "STATE",         self.v_state,   1, 1)
        lf(ci, "PINCODE",       self.v_pincode, 1, 2)

        # ── Academic info ─────────────────────
        section_header(form, "ACADEMIC INFORMATION")
        ai = tk.Frame(form, bg=WHITE)
        ai.pack(fill="x", padx=8)
        for i in range(3): ai.columnconfigure(i, weight=1)

        self.v_course     = tk.StringVar(value=COURSES[0])
        self.v_marks10    = tk.StringVar()
        self.v_marks12    = tk.StringVar()
        self.v_entrance   = tk.StringVar()
        self.v_prev_inst  = tk.StringVar()
        self.v_year       = tk.StringVar(value=str(datetime.now().year))

        lf(ai, "COURSE APPLIED",      self.v_course,    0, 0, combo=COURSES, width=28)
        lf(ai, "ADMISSION YEAR",      self.v_year,      0, 1)
        lf(ai, "PREVIOUS INSTITUTION",self.v_prev_inst, 0, 2)
        lf(ai, "CLASS 10 % / CGPA",   self.v_marks10,   1, 0, required=True)
        lf(ai, "CLASS 12 % / CGPA",   self.v_marks12,   1, 1, required=True)
        lf(ai, "ENTRANCE SCORE",      self.v_entrance,  1, 2)

        # ── Guardian info ─────────────────────
        section_header(form, "GUARDIAN / PARENT INFORMATION")
        gi = tk.Frame(form, bg=WHITE)
        gi.pack(fill="x", padx=8)
        for i in range(3): gi.columnconfigure(i, weight=1)

        self.v_gname  = tk.StringVar()
        self.v_grel   = tk.StringVar(value="Father")
        self.v_gphone = tk.StringVar()
        self.v_ginc   = tk.StringVar()

        lf(gi, "GUARDIAN NAME",    self.v_gname,  0, 0, required=True)
        lf(gi, "RELATIONSHIP",     self.v_grel,   0, 1,
           combo=["Father","Mother","Sibling","Spouse","Guardian"])
        lf(gi, "GUARDIAN PHONE",   self.v_gphone, 0, 2)
        lf(gi, "ANNUAL INCOME (₹)",self.v_ginc,   1, 0)

        # ── Buttons ───────────────────────────
        btn_f = tk.Frame(form, bg=WHITE)
        btn_f.pack(fill="x", padx=16, pady=18)

        tk.Button(btn_f, text="  SUBMIT APPLICATION  →",
                  font=F_BTN, bg=GOLD, fg=DARK,
                  activebackground=GOLD2, relief="flat",
                  cursor="hand2", padx=20, pady=10,
                  command=self._submit_admission).pack(side="left", padx=(0, 10))

        tk.Button(btn_f, text="  CLEAR FORM  ↺",
                  font=F_BTN, bg=CREAM, fg=DARK,
                  activebackground=BORDER, relief="flat",
                  cursor="hand2", padx=16, pady=10,
                  command=self._clear_form).pack(side="left")

    def _submit_admission(self):
        # Validation
        errors = []
        if not self.v_fname.get().strip():  errors.append("First name is required.")
        if not self.v_lname.get().strip():  errors.append("Last name is required.")
        if not self.v_dob.get().strip():    errors.append("Date of birth is required.")
        if not self.v_email.get().strip():  errors.append("Email is required.")
        if not self.v_phone.get().strip():  errors.append("Phone is required.")
        if not self.v_marks10.get().strip():errors.append("Class 10 marks are required.")
        if not self.v_marks12.get().strip():errors.append("Class 12 marks are required.")
        if not self.v_gname.get().strip():  errors.append("Guardian name is required.")

        email = self.v_email.get().strip()
        if email and not re.match(r"[^@]+@[^@]+\.[^@]+", email):
            errors.append("Invalid email format.")

        if errors:
            messagebox.showerror("Validation Error", "\n".join(errors))
            return

        student = {
            "id":           gen_id(self.db),
            "fname":        self.v_fname.get().strip(),
            "lname":        self.v_lname.get().strip(),
            "dob":          self.v_dob.get().strip(),
            "gender":       self.v_gender.get(),
            "blood":        self.v_blood.get(),
            "category":     self.v_cat.get(),
            "email":        email,
            "phone":        self.v_phone.get().strip(),
            "address":      self.v_address.get().strip(),
            "city":         self.v_city.get().strip(),
            "state":        self.v_state.get().strip(),
            "pincode":      self.v_pincode.get().strip(),
            "course":       self.v_course.get(),
            "year":         self.v_year.get().strip(),
            "prev_inst":    self.v_prev_inst.get().strip(),
            "marks10":      self.v_marks10.get().strip(),
            "marks12":      self.v_marks12.get().strip(),
            "entrance":     self.v_entrance.get().strip(),
            "guardian":     self.v_gname.get().strip(),
            "g_rel":        self.v_grel.get(),
            "g_phone":      self.v_gphone.get().strip(),
            "g_income":     self.v_ginc.get().strip(),
            "status":       "Pending",
            "applied_on":   datetime.now().strftime("%d/%m/%Y %H:%M"),
            "remarks":      "",
        }

        self.db["students"].append(student)
        save_data(self.db)

        messagebox.showinfo("Application Submitted",
                            f"✅ Application submitted successfully!\n\n"
                            f"Admission ID:  {student['id']}\n"
                            f"Student Name:  {student['fname']} {student['lname']}\n"
                            f"Course:        {student['course']}\n"
                            f"Status:        Pending")
        self._clear_form()

    def _clear_form(self):
        for v in [self.v_fname, self.v_lname, self.v_dob, self.v_email,
                  self.v_phone, self.v_address, self.v_city, self.v_state,
                  self.v_pincode, self.v_marks10, self.v_marks12, self.v_entrance,
                  self.v_prev_inst, self.v_gname, self.v_gphone, self.v_ginc]:
            v.set("")
        self.v_gender.set(GENDERS[0])
        self.v_blood.set(BLOOD_GRP[0])
        self.v_cat.set(CATEGORIES[0])
        self.v_course.set(COURSES[0])
        self.v_grel.set("Father")
        self.v_year.set(str(datetime.now().year))

    # ══════════════════════════════════════════
    #  PAGE: ALL RECORDS
    # ══════════════════════════════════════════
    def _page_records(self):
        f = tk.Frame(self.content, bg=BG)
        f.pack(fill="both", expand=True, padx=16, pady=12)

        # Filter bar
        bar = tk.Frame(f, bg=WHITE, highlightthickness=1,
                       highlightbackground=BORDER)
        bar.pack(fill="x", pady=(0, 8))

        tk.Label(bar, text="FILTER BY STATUS:", font=F_LABEL,
                 bg=WHITE, fg=MUTED).pack(side="left", padx=12, pady=8)

        self.v_filter_status = tk.StringVar(value="All")
        for status in ["All"] + STATUSES:
            tk.Radiobutton(bar, text=status,
                           variable=self.v_filter_status, value=status,
                           font=F_SMALL, bg=WHITE, fg=DARK,
                           selectcolor=WHITE, activebackground=WHITE,
                           command=self._refresh_records).pack(side="left", padx=6)

        tk.Button(bar, text="↻ REFRESH", font=F_BTN, bg=GOLD, fg=DARK,
                  relief="flat", cursor="hand2", padx=10, pady=4,
                  command=self._refresh_records).pack(side="right", padx=12, pady=6)

        tk.Label(bar, textvariable=tk.StringVar(value=""), font=F_SMALL,
                 bg=WHITE, fg=MUTED).pack(side="right", padx=4)

        self.records_frame = tk.Frame(f, bg=BG)
        self.records_frame.pack(fill="both", expand=True)
        self._refresh_records()

    def _refresh_records(self):
        for w in self.records_frame.winfo_children():
            w.destroy()
        status_filter = self.v_filter_status.get() if hasattr(self, "v_filter_status") else "All"
        students = self.db["students"]
        if status_filter != "All":
            students = [s for s in students if s["status"] == status_filter]
        self._build_table(self.records_frame, list(reversed(students)))

    # ══════════════════════════════════════════
    #  PAGE: SEARCH
    # ══════════════════════════════════════════
    def _page_search(self):
        f = tk.Frame(self.content, bg=BG)
        f.pack(fill="both", expand=True, padx=16, pady=12)

        search_card = tk.Frame(f, bg=WHITE, highlightthickness=1,
                               highlightbackground=BORDER)
        search_card.pack(fill="x", pady=(0, 12))

        tk.Label(search_card, text="SEARCH STUDENT", font=F_TITLE,
                 bg=WHITE, fg=DARK).pack(anchor="w", padx=16, pady=(12, 4))
        tk.Frame(search_card, bg=GOLD, height=2).pack(fill="x")

        row = tk.Frame(search_card, bg=WHITE)
        row.pack(fill="x", padx=16, pady=12)

        self.v_search = tk.StringVar()
        tk.Label(row, text="SEARCH:", font=F_LABEL, bg=WHITE, fg=MUTED).pack(side="left")
        ent = tk.Entry(row, textvariable=self.v_search, font=F_INPUT,
                       bg=CREAM, fg=DARK, relief="flat",
                       highlightthickness=1, highlightbackground=BORDER,
                       highlightcolor=GOLD, width=40, insertbackground=GOLD)
        ent.pack(side="left", ipady=6, padx=(8, 8))

        self.v_search_by = tk.StringVar(value="Name")
        for opt in ["Name", "ID", "Course", "Email", "Phone"]:
            tk.Radiobutton(row, text=opt, variable=self.v_search_by, value=opt,
                           font=F_SMALL, bg=WHITE, fg=DARK,
                           selectcolor=WHITE, activebackground=WHITE).pack(side="left", padx=4)

        tk.Button(row, text="  SEARCH  ⌕",
                  font=F_BTN, bg=BLUE, fg=WHITE,
                  activebackground=NAVY, relief="flat",
                  cursor="hand2", padx=14, pady=6,
                  command=self._do_search).pack(side="left", padx=(8, 0))

        ent.bind("<Return>", lambda e: self._do_search())

        self.search_results = tk.Frame(f, bg=BG)
        self.search_results.pack(fill="both", expand=True)

    def _do_search(self):
        for w in self.search_results.winfo_children():
            w.destroy()
        q  = self.v_search.get().strip().lower()
        by = self.v_search_by.get()
        if not q:
            messagebox.showinfo("Search", "Please enter a search term.")
            return
        key_map = {
            "Name":   lambda s: f"{s['fname']} {s['lname']}".lower(),
            "ID":     lambda s: s["id"].lower(),
            "Course": lambda s: s["course"].lower(),
            "Email":  lambda s: s["email"].lower(),
            "Phone":  lambda s: s["phone"].lower(),
        }
        results = [s for s in self.db["students"] if q in key_map[by](s)]
        tk.Label(self.search_results,
                 text=f"Found {len(results)} result(s) for '{self.v_search.get()}'",
                 font=F_LABEL, bg=BG, fg=MUTED).pack(anchor="w", padx=4, pady=(0, 6))
        self._build_table(self.search_results, results)

    # ══════════════════════════════════════════
    #  PAGE: UPDATE STATUS
    # ══════════════════════════════════════════
    def _page_update_status(self):
        f = tk.Frame(self.content, bg=BG)
        f.pack(fill="both", expand=True, padx=16, pady=12)

        top = tk.Frame(f, bg=WHITE, highlightthickness=1,
                       highlightbackground=BORDER)
        top.pack(fill="x", pady=(0, 12))

        tk.Label(top, text="UPDATE ADMISSION STATUS", font=F_TITLE,
                 bg=WHITE, fg=DARK).pack(anchor="w", padx=16, pady=(12, 4))
        tk.Frame(top, bg=GOLD, height=2).pack(fill="x")

        row = tk.Frame(top, bg=WHITE)
        row.pack(fill="x", padx=16, pady=12)

        self.v_upd_id = tk.StringVar()
        tk.Label(row, text="ADMISSION ID:", font=F_LABEL, bg=WHITE, fg=MUTED).pack(side="left")
        tk.Entry(row, textvariable=self.v_upd_id, font=F_INPUT,
                 bg=CREAM, fg=DARK, relief="flat",
                 highlightthickness=1, highlightbackground=BORDER,
                 highlightcolor=GOLD, width=14, insertbackground=GOLD).pack(side="left", ipady=6, padx=8)

        tk.Button(row, text="LOAD STUDENT",
                  font=F_BTN, bg=NAVY, fg=WHITE,
                  activebackground=BLUE, relief="flat",
                  cursor="hand2", padx=12, pady=6,
                  command=self._load_for_update).pack(side="left")

        # Detail card (hidden until loaded)
        self.upd_card = tk.Frame(f, bg=WHITE, highlightthickness=1,
                                 highlightbackground=BORDER)

        self._upd_name_var   = tk.StringVar()
        self._upd_course_var = tk.StringVar()
        self._upd_status_var = tk.StringVar()
        self._upd_remark_var = tk.StringVar()

        self.upd_card.pack(fill="x", pady=4)
        info_f = tk.Frame(self.upd_card, bg=WHITE)
        info_f.pack(fill="x", padx=16, pady=12)

        tk.Label(info_f, text="NAME:", font=F_LABEL, bg=WHITE, fg=MUTED,
                 width=12, anchor="w").grid(row=0, column=0, sticky="w")
        tk.Label(info_f, textvariable=self._upd_name_var,
                 font=F_INPUT, bg=WHITE, fg=DARK, anchor="w").grid(row=0, column=1, sticky="w")
        tk.Label(info_f, text="COURSE:", font=F_LABEL, bg=WHITE, fg=MUTED,
                 width=12, anchor="w").grid(row=1, column=0, sticky="w", pady=4)
        tk.Label(info_f, textvariable=self._upd_course_var,
                 font=F_INPUT, bg=WHITE, fg=DARK, anchor="w").grid(row=1, column=1, sticky="w")

        tk.Label(info_f, text="NEW STATUS:", font=F_LABEL, bg=WHITE, fg=MUTED,
                 width=12, anchor="w").grid(row=2, column=0, sticky="w", pady=4)
        ttk.Combobox(info_f, textvariable=self._upd_status_var,
                     values=STATUSES, font=F_INPUT,
                     state="readonly", width=18).grid(row=2, column=1, sticky="w", ipady=4)

        tk.Label(info_f, text="REMARKS:", font=F_LABEL, bg=WHITE, fg=MUTED,
                 width=12, anchor="w").grid(row=3, column=0, sticky="w", pady=4)
        tk.Entry(info_f, textvariable=self._upd_remark_var, font=F_INPUT,
                 bg=CREAM, fg=DARK, relief="flat",
                 highlightthickness=1, highlightbackground=BORDER,
                 highlightcolor=GOLD, width=40, insertbackground=GOLD
                 ).grid(row=3, column=1, sticky="ew", ipady=5)

        tk.Button(info_f, text="  SAVE CHANGES  ✔",
                  font=F_BTN, bg=GREEN, fg=WHITE,
                  activebackground="#145a32", relief="flat",
                  cursor="hand2", padx=16, pady=8,
                  command=self._save_status_update).grid(row=4, column=1,
                                                         sticky="w", pady=12)

        # Recent updates table
        section_header(f, "RECENT STATUS CHANGES")
        pending_students = [s for s in self.db["students"] if s["status"] == "Pending"]
        self._build_table(f, list(reversed(self.db["students"]))[:15], compact=True)

    def _load_for_update(self):
        sid = self.v_upd_id.get().strip().upper()
        student = next((s for s in self.db["students"] if s["id"] == sid), None)
        if not student:
            messagebox.showerror("Not Found", f"No student found with ID: {sid}")
            return
        self._upd_name_var.set(f"{student['fname']} {student['lname']}")
        self._upd_course_var.set(student["course"])
        self._upd_status_var.set(student["status"])
        self._upd_remark_var.set(student.get("remarks", ""))
        self._selected_id = sid

    def _save_status_update(self):
        if not self._selected_id:
            messagebox.showinfo("Info", "Please load a student first.")
            return
        for s in self.db["students"]:
            if s["id"] == self._selected_id:
                s["status"]  = self._upd_status_var.get()
                s["remarks"] = self._upd_remark_var.get()
                break
        save_data(self.db)
        messagebox.showinfo("Saved",
                            f"✅ Status updated to '{self._upd_status_var.get()}' "
                            f"for {self._upd_name_var.get()}")

    # ══════════════════════════════════════════
    #  PAGE: REPORT
    # ══════════════════════════════════════════
    def _page_report(self):
        from collections import Counter
        f = tk.Frame(self.content, bg=BG)
        f.pack(fill="both", expand=True, padx=16, pady=12)

        students = self.db["students"]
        total    = len(students)

        section_header(f, "ADMISSION SUMMARY REPORT")

        stats_f = tk.Frame(f, bg=WHITE, highlightthickness=1,
                           highlightbackground=BORDER)
        stats_f.pack(fill="x", pady=(0, 10))

        def stat_row(label, value, color=DARK):
            r = tk.Frame(stats_f, bg=WHITE)
            r.pack(fill="x", padx=16, pady=3)
            tk.Label(r, text=label, font=F_LABEL, bg=WHITE,
                     fg=MUTED, width=30, anchor="w").pack(side="left")
            tk.Label(r, text=str(value), font=F_MONO, bg=WHITE,
                     fg=color).pack(side="left")

        tk.Frame(stats_f, bg=GOLD, height=3).pack(fill="x")
        stat_row("Total Applications",     total)
        stat_row("Approved",               sum(1 for s in students if s["status"]=="Approved"),  GREEN)
        stat_row("Pending",                sum(1 for s in students if s["status"]=="Pending"),   "#E67E22")
        stat_row("Rejected",               sum(1 for s in students if s["status"]=="Rejected"),  RED)
        stat_row("Waitlisted",             sum(1 for s in students if s["status"]=="Waitlisted"),"#8E44AD")
        stat_row("Fee Pending",            sum(1 for s in students if s["status"]=="Fee Pending"),BLUE)
        tk.Frame(stats_f, bg=BORDER, height=1).pack(fill="x", padx=16, pady=4)
        stat_row("Unique Courses Applied", len(set(s["course"] for s in students)))
        stat_row("Male Students",          sum(1 for s in students if s["gender"]=="Male"))
        stat_row("Female Students",        sum(1 for s in students if s["gender"]=="Female"))
        tk.Frame(stats_f, bg=WHITE, height=8).pack()

        # ── Top courses ───────────────────────
        if students:
            section_header(f, "TOP COURSES BY APPLICATIONS")
            c_f = tk.Frame(f, bg=WHITE, highlightthickness=1, highlightbackground=BORDER)
            c_f.pack(fill="x", pady=(0, 10))
            tk.Frame(c_f, bg=BLUE, height=3).pack(fill="x")
            dist = Counter(s["course"] for s in students)
            for rank, (course, cnt) in enumerate(dist.most_common(8), 1):
                r = tk.Frame(c_f, bg=WHITE if rank % 2 == 0 else CREAM)
                r.pack(fill="x")
                tk.Label(r, text=f"  #{rank}", font=F_LABEL, bg=r["bg"],
                         fg=GOLD, width=5).pack(side="left", pady=5)
                tk.Label(r, text=course, font=F_TABLE, bg=r["bg"],
                         fg=DARK, width=40, anchor="w").pack(side="left")
                tk.Label(r, text=f"{cnt} applications", font=F_SMALL,
                         bg=r["bg"], fg=MUTED).pack(side="left")

        # ── Export button ─────────────────────
        section_header(f, "EXPORT DATA")
        exp_f = tk.Frame(f, bg=WHITE, highlightthickness=1, highlightbackground=BORDER)
        exp_f.pack(fill="x")
        tk.Frame(exp_f, bg=GREEN, height=3).pack(fill="x")
        btn_row = tk.Frame(exp_f, bg=WHITE)
        btn_row.pack(fill="x", padx=16, pady=14)

        tk.Button(btn_row, text="  EXPORT TO CSV  ⬇",
                  font=F_BTN, bg=GREEN, fg=WHITE,
                  activebackground="#145a32", relief="flat",
                  cursor="hand2", padx=16, pady=8,
                  command=self._export_csv).pack(side="left", padx=(0, 10))

        tk.Button(btn_row, text="  EXPORT TO JSON  ⬇",
                  font=F_BTN, bg=BLUE, fg=WHITE,
                  activebackground=NAVY, relief="flat",
                  cursor="hand2", padx=16, pady=8,
                  command=self._export_json).pack(side="left")

    def _export_csv(self):
        if not self.db["students"]:
            messagebox.showinfo("Export", "No data to export.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".csv",
                                            filetypes=[("CSV files", "*.csv")],
                                            initialfile="admissions_export.csv")
        if not path:
            return
        keys = list(self.db["students"][0].keys())
        with open(path, "w", encoding="utf-8") as fp:
            fp.write(",".join(keys) + "\n")
            for s in self.db["students"]:
                fp.write(",".join(str(s.get(k, "")).replace(",", ";") for k in keys) + "\n")
        messagebox.showinfo("Exported", f"✅ Data exported to:\n{path}")

    def _export_json(self):
        path = filedialog.asksaveasfilename(defaultextension=".json",
                                            filetypes=[("JSON files", "*.json")],
                                            initialfile="admissions_export.json")
        if not path:
            return
        with open(path, "w") as f:
            json.dump(self.db["students"], f, indent=2)
        messagebox.showinfo("Exported", f"✅ JSON exported to:\n{path}")

    # ══════════════════════════════════════════
    #  SHARED: TABLE BUILDER
    # ══════════════════════════════════════════
    def _build_table(self, parent, students, compact=False):
        wrapper = tk.Frame(parent, bg=BG)
        wrapper.pack(fill="both", expand=True)

        canvas = tk.Canvas(wrapper, bg=BG, highlightthickness=0)
        vsb    = ttk.Scrollbar(wrapper, orient="vertical",   command=canvas.yview)
        hsb    = ttk.Scrollbar(wrapper, orient="horizontal", command=canvas.xview)
        canvas.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        vsb.pack(side="right",  fill="y")
        hsb.pack(side="bottom", fill="x")
        canvas.pack(side="left", fill="both", expand=True)

        tbl = tk.Frame(canvas, bg=WHITE)
        canvas.create_window((0, 0), window=tbl, anchor="nw")
        tbl.bind("<Configure>",
                 lambda e: canvas.configure(scrollregion=canvas.bbox("all")))

        # Header
        cols = ["ID", "Name", "Course", "Gender", "Phone", "Marks12", "Status", "Applied On"]
        widths = [8, 18, 28, 8, 13, 8, 14, 16]

        hdr = tk.Frame(tbl, bg=NAVY)
        hdr.pack(fill="x")
        for col, w in zip(cols, widths):
            tk.Label(hdr, text=col, font=F_LABEL, bg=NAVY, fg=GOLD2,
                     width=w, anchor="w", padx=6, pady=7).pack(side="left")

        if not students:
            tk.Label(tbl, text="No records found.", font=F_INPUT,
                     bg=WHITE, fg=MUTED, pady=20).pack()
            return

        for i, s in enumerate(students):
            row_bg = WHITE if i % 2 == 0 else CREAM
            row = tk.Frame(tbl, bg=row_bg,
                           highlightthickness=1, highlightbackground=BORDER)
            row.pack(fill="x")

            status_color = STATUS_COLOR.get(s["status"], MUTED)
            vals = [
                s["id"],
                f"{s['fname']} {s['lname']}",
                s["course"][:30],
                s.get("gender", "")[:1],
                s.get("phone", ""),
                s.get("marks12", ""),
                s["status"],
                s.get("applied_on", "")[:10],
            ]
            for j, (val, w) in enumerate(zip(vals, widths)):
                color = status_color if j == 6 else DARK
                tk.Label(row, text=str(val), font=F_TABLE, bg=row_bg,
                         fg=color, width=w, anchor="w", padx=6, pady=5).pack(side="left")

            # Click to view detail
            row.bind("<Button-1>", lambda e, st=s: self._show_detail(st))
            for child in row.winfo_children():
                child.bind("<Button-1>", lambda e, st=s: self._show_detail(st))

    # ── Detail popup ─────────────────────────
    def _show_detail(self, student):
        win = tk.Toplevel(self)
        win.title(f"Student Detail — {student['id']}")
        win.configure(bg=WHITE)
        win.geometry("520x600")
        win.resizable(False, False)

        tk.Frame(win, bg=GOLD, height=4).pack(fill="x")
        tk.Label(win,
                 text=f"{student['fname']} {student['lname']}",
                 font=("Palatino Linotype", 16, "bold"),
                 bg=WHITE, fg=DARK).pack(anchor="w", padx=20, pady=(14, 2))
        tk.Label(win,
                 text=f"ID: {student['id']}  •  {student['course']}",
                 font=F_SUB, bg=WHITE, fg=MUTED).pack(anchor="w", padx=20)

        status_color = STATUS_COLOR.get(student["status"], MUTED)
        tk.Label(win, text=f"  {student['status']}  ",
                 font=F_BTN, bg=status_color, fg=WHITE).pack(anchor="w", padx=20, pady=6)

        tk.Frame(win, bg=BORDER, height=1).pack(fill="x", padx=20)

        scroll_f = tk.Frame(win, bg=WHITE)
        scroll_f.pack(fill="both", expand=True, padx=20, pady=10)

        def detail(label, value):
            r = tk.Frame(scroll_f, bg=WHITE)
            r.pack(fill="x", pady=2)
            tk.Label(r, text=label, font=F_LABEL, bg=WHITE,
                     fg=MUTED, width=22, anchor="w").pack(side="left")
            tk.Label(r, text=str(value), font=F_INPUT, bg=WHITE,
                     fg=DARK, anchor="w").pack(side="left")

        detail("Date of Birth",   student.get("dob", ""))
        detail("Gender / Blood",  f"{student.get('gender','')}  /  {student.get('blood','')}")
        detail("Category",        student.get("category", ""))
        detail("Email",           student.get("email", ""))
        detail("Phone",           student.get("phone", ""))
        detail("Address",         f"{student.get('address','')} {student.get('city','')} {student.get('state','')} {student.get('pincode','')}".strip())
        detail("Class 10 Marks",  student.get("marks10", ""))
        detail("Class 12 Marks",  student.get("marks12", ""))
        detail("Entrance Score",  student.get("entrance", "—"))
        detail("Previous Inst.",  student.get("prev_inst", "—"))
        detail("Guardian",        f"{student.get('guardian','')} ({student.get('g_rel','')})")
        detail("Guardian Phone",  student.get("g_phone", ""))
        detail("Family Income",   student.get("g_income", ""))
        detail("Applied On",      student.get("applied_on", ""))
        detail("Remarks",         student.get("remarks", "—"))

        tk.Button(win, text="CLOSE", font=F_BTN, bg=NAVY, fg=WHITE,
                  relief="flat", cursor="hand2", padx=20, pady=8,
                  command=win.destroy).pack(pady=12)


# ──────────────────────────────────────────────────────
if __name__ == "__main__":
    app = AdmissionApp()
    app.mainloop()
