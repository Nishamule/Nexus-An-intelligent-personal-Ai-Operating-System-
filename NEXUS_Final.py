import os
import time
import math
import zipfile
import threading
import tkinter as tk
from tkinter import ttk, filedialog, simpledialog, messagebox
from datetime import datetime
import webbrowser
import tkinter as tk
import math
from reportlab.lib.pagesizes import A4
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from datetime import datetime



from queue import Queue

# Optional libs
try:
    import psutil
except:
    psutil = None

try:
    import requests
except:
    requests = None

try:
    import feedparser
except:
    feedparser = None

try:
    import pyautogui
except:
    pyautogui = None

try:
    import pyttsx3
except:
    pyttsx3 = None

try:
    import speech_recognition as sr
except:
    sr = None


CITY_WEATHER = "Solapur"
SUMMARY_FILE = "NEXUS_ACTIVITY_SUMMARY.txt"


# ==========================================================
# ✅ TOAST NOTIFICATION SYSTEM
# ==========================================================
class Toast:
    def __init__(self, root):
        self.root = root
        self.active = []

    def show(self, title, msg, kind="info", duration=2600):
        colors = {"success": "#22c55e", "warning": "#facc15", "error": "#ef4444", "info": "#38bdf8"}
        color = colors.get(kind, "#38bdf8")

        win = tk.Toplevel(self.root)
        win.overrideredirect(True)
        win.attributes("-topmost", True)
        win.configure(bg="#0b1220")

        sw = win.winfo_screenwidth()
        w, h = 520, 110
        x = (sw // 2) - (w // 2)
        y = 18 + len(self.active) * (h + 10)
        win.geometry(f"{w}x{h}+{x}+{y}")

        outer = tk.Frame(win, bg="#0b1220")
        outer.pack(fill="both", expand=True)
        tk.Frame(outer, bg=color, width=10).pack(side="left", fill="y")

        body = tk.Frame(outer, bg="#0b1220")
        body.pack(side="left", fill="both", expand=True, padx=12, pady=10)

        tk.Label(body, text=title, fg="white", bg="#0b1220",
                 font=("Segoe UI", 12, "bold")).pack(anchor="w")
        tk.Label(body, text=msg, fg="#cbd5e1", bg="#0b1220",
                 font=("Segoe UI", 10), wraplength=410, justify="left").pack(anchor="w")

        self.active.append(win)
        win.after(duration, lambda: self.close(win))

    def close(self, win):
        try:
            if win in self.active:
                self.active.remove(win)
            win.destroy()
        except:
            pass


# ==========================================================
# ✅ FINAL NEXUS LOGO (Perfect Wave Alignment Version)
# ==========================================================

class NexusHomeLogo(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg="#f2f2f2")

        self.canvas = tk.Canvas(self, bg="#f2f2f2", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)

        # Wave settings
        self.wave_length = 430
        self.amplitude = 70
        self.lines = 22
        self.speed = 0.02
        self.phase = 0

        self.wave_items = []
        for _ in range(self.lines):
            line = self.canvas.create_line(
                0, 0, 0, 0,
                fill="#2f65a7",
                width=3,
                capstyle=tk.ROUND
            )
            self.wave_items.append(line)

        # TITLE
        self.title = self.canvas.create_text(
            0, 0,
            text="NEXUS",
            fill="black",
            font=("Segoe UI", 54, "bold")
        )



        # SUBTITLE
        self.subtitle = self.canvas.create_text(
            0, 0,
            text="AI PERSONAL OPERATING SYSTEM",
            fill="#444",
            font=("Segoe UI", 20, "bold")
        )

        # TAGLINE
        self.tagline = self.canvas.create_text(
            0, 0,
            text="Think it. Say it. NEXUS does it.",
            fill="#2f65a7",
            font=("Segoe UI", 16, "bold")
        )

        self.bind("<Configure>", self._on_resize)
        self.animate()

    def _on_resize(self, event=None):
        self.update_layout()

    def update_layout(self):
        w = self.winfo_width()
        h = self.winfo_height()

        self.center_x = w // 2
        self.center_y = h // 2 - 40

        # Position text
        self.canvas.coords(self.title, self.center_x, self.center_y + 140)
        self.canvas.coords(self.subtitle, self.center_x, self.center_y + 190)
        self.canvas.coords(self.tagline, self.center_x, self.center_y + 230)

    def animate(self):
        w = self.winfo_width()
        h = self.winfo_height()

        center_x = w // 2
        center_y = h // 2 - 180

        for i, line in enumerate(self.wave_items):
            points = []
            offset = (i - self.lines / 2) * 4

            for x in range(-self.wave_length, self.wave_length, 10):
                y = (
                    math.sin((x / 70) + self.phase + i * 0.18)
                    * self.amplitude
                    * math.exp(-abs(x) / 320)
                )
                points.extend([center_x + x, center_y + y + offset])

            self.canvas.coords(line, *points)

        self.phase += self.speed
        self.after(30, self.animate)



# ==========================================================
# ✅ SECURITY DASHBOARD
# ==========================================================
class SecurityDashboard(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg="#061824")

        self.cpu_var = tk.StringVar(value="0%")
        self.ram_var = tk.StringVar(value="0%")
        self.disk_var = tk.StringVar(value="0%")
        self.batt_var = tk.StringVar(value="N/A")

        header = tk.Frame(self, bg="#04121b", height=70)
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(header, text="🛡️ SECURITY MONITORING DASHBOARD",
                 fg="white", bg="#04121b",
                 font=("Segoe UI", 16, "bold")).pack(side="left", padx=25)

        self.status_lbl = tk.Label(header, text="Status: OFF",
                                   fg="#ef4444", bg="#04121b",
                                   font=("Segoe UI", 12, "bold"))
        self.status_lbl.pack(side="right", padx=25)

        cards = tk.Frame(self, bg="#061824")
        cards.pack(fill="x", padx=25, pady=25)

        self.card(cards, "CPU", self.cpu_var, "#38bdf8")
        self.card(cards, "RAM", self.ram_var, "#a78bfa")
        self.card(cards, "DISK", self.disk_var, "#fb7185")
        self.card(cards, "BATTERY", self.batt_var, "#facc15")

        self.activity = tk.Listbox(self, bg="#0b1220", fg="white",
                                   font=("Consolas", 11),
                                   bd=0, highlightthickness=0)
        self.activity.pack(fill="both", expand=True, padx=25, pady=10)

        self.stop_btn = ttk.Button(self, text="⛔ Stop Monitoring")
        self.stop_btn.pack(pady=18)

    def card(self, parent, title, var, color):
        c = tk.Frame(parent, bg="#04121b", width=230, height=92)
        c.pack(side="left", padx=10)
        c.pack_propagate(False)
        tk.Label(c, text=title, fg=color, bg="#04121b",
                 font=("Segoe UI", 11, "bold")).pack(anchor="w", padx=12, pady=(10, 0))
        tk.Label(c, textvariable=var, fg="white", bg="#04121b",
                 font=("Segoe UI", 20, "bold")).pack(anchor="w", padx=12)

    def set_status(self, on=True):
        if on:
            self.status_lbl.config(text="Status: ON", fg="#22c55e")
        else:
            self.status_lbl.config(text="Status: OFF", fg="#ef4444")

    def update_stats(self, cpu, ram, disk, batt):
        self.cpu_var.set(f"{cpu:.1f}%")
        self.ram_var.set(f"{ram:.1f}%")
        self.disk_var.set(f"{disk:.1f}%")
        self.batt_var.set(batt)

    def add_activity(self, msg):
        self.activity.insert(tk.END, msg)
        self.activity.yview_moveto(1)


# ==========================================================
# ✅ STUDY MODE PAGE
# ==========================================================
class StudyModePage(tk.Frame):
    def __init__(self, parent, exit_callback):
        super().__init__(parent, bg="#020617")
        tk.Label(self, text="📚 STUDY MODE ACTIVE",
                 fg="#facc15", bg="#020617",
                 font=("Segoe UI", 34, "bold")).pack(pady=80)

        ttk.Button(self, text="✅ Stop Study Mode (Exit)", command=exit_callback).pack(pady=40)
        tk.Label(self, text="Tip: Press ESC anytime to exit Study Mode",
                 fg="#94a3b8", bg="#020617", font=("Segoe UI", 12)).pack(pady=10)


# ==========================================================
# ✅ NEWS PAGE
# ==========================================================
class NewsPage(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg="#071427")
        tk.Label(self, text="📰 NEXUS LATEST NEWS",
                 fg="white", bg="#071427",
                 font=("Segoe UI", 26, "bold")).pack(pady=18)

        box = tk.Frame(self, bg="#071427")
        box.pack(fill="both", expand=True, padx=35, pady=10)

        self.canvas = tk.Canvas(box, bg="#0b1220", highlightthickness=0)
        self.scroll = ttk.Scrollbar(box, orient="vertical", command=self.canvas.yview)
        self.scroll.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)

        self.canvas.configure(yscrollcommand=self.scroll.set)
        self.inner = tk.Frame(self.canvas, bg="#0b1220")
        self.canvas.create_window((0, 0), window=self.inner, anchor="nw")
        self.inner.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))

    def clear(self):
        for w in self.inner.winfo_children():
            w.destroy()

    def add_card(self, title, source, link, published):
        card = tk.Frame(self.inner, bg="#111827", padx=15, pady=12)
        card.pack(fill="x", padx=15, pady=10)
        tk.Label(card, text=title, fg="white", bg="#111827",
                 font=("Segoe UI", 12, "bold"),
                 wraplength=950, justify="left").pack(anchor="w")
        tk.Label(card, text=f"{source}  •  {published}",
                 fg="#94a3b8", bg="#111827", font=("Segoe UI", 10)).pack(anchor="w", pady=5)
        ttk.Button(card, text="Read Full News", command=lambda: webbrowser.open(link)).pack(anchor="w")



# ==========================================================
# ✅ MAIN NEXUS FULL SYSTEM
# ==========================================================
class NexusFinalSystem:
    def __init__(self):
        self.study_mode = False
        self.monitoring = False
       

        # Voice engine
        self.engine = None
        self.speech_queue = Queue()
        if pyttsx3:
            self.engine = pyttsx3.init()
            self.engine.setProperty("rate", 170)
            threading.Thread(target=self._speech_worker, daemon=True).start()

        # UI
        self.root = tk.Tk()
        self.root.title("NEXUS - FINAL ALL WORKING")
        self.root.state("zoomed")

        self.toast = Toast(self.root)

        self.container = tk.Frame(self.root)
        self.container.pack(fill="both", expand=True)

        self.home = NexusHomeLogo(self.container)
        self.security = SecurityDashboard(self.container)
        self.study = StudyModePage(self.container, self.stop_study_mode)
        self.news = NewsPage(self.container)

        for p in [self.home, self.security, self.study, self.news]:
            p.place(relx=0, rely=0, relwidth=1, relheight=1)

        self.security.stop_btn.config(command=self.stop_monitoring)

        # ✅ Activity Summary Panel
        self.summary_box = tk.Text(
            self.root, bg="#0b1220", fg="white",
            font=("Consolas", 10),
            height=8, bd=0, highlightthickness=0
        )
        self.summary_box.pack(fill="x", side="bottom")

        # Command bar
        bar = tk.Frame(self.root, bg="#04131b")
        bar.pack(fill="x", side="bottom")

        tk.Label(bar, text="Command:", fg="#38bdf8", bg="#04131b",
                 font=("Segoe UI", 11, "bold")).pack(side="left", padx=10)

        self.entry = ttk.Entry(bar, font=("Segoe UI", 12))
        self.entry.pack(side="left", fill="x", expand=True, padx=10, pady=8)
        self.entry.bind("<Return>", lambda e: self.run_command(self.entry.get()))

        ttk.Button(bar, text="Run", command=lambda: self.run_command(self.entry.get())).pack(side="left", padx=5)
        ttk.Button(bar, text="Home", command=lambda: self.show("home")).pack(side="left", padx=5)
        ttk.Button(bar, text="News", command=self.latest_news).pack(side="left", padx=5)

        # ESC unlock from study mode
        self.root.bind("<Escape>", lambda e: self.stop_study_mode() if self.study_mode else None)

        self.show("home")
        self.toast.show("NEXUS ✅ Online", "All features loaded", "success")
        self.say_and_log("Hello! I am Nexus. What can I help you with?")
        self.root.after(2000, self.update_monitor)

        self.start_voice_listener()

    def save_summary(self, msg):
        try:
            with open(SUMMARY_FILE, "a", encoding="utf-8") as f:
                f.write(msg + "\n")
        except:
            pass

    def log(self, msg):
        line = f"{datetime.now().strftime('%H:%M:%S')} | {msg}"
        self.summary_box.insert(tk.END, line + "\n")
        self.summary_box.see(tk.END)
        self.save_summary(line)

    def _speech_worker(self):
        while True:
            txt = self.speech_queue.get()
            try:
                self.engine.say(txt)
                self.engine.runAndWait()
            except:
                pass
            self.speech_queue.task_done()

    def speak(self, text):
        if self.engine:
            self.speech_queue.put(text)

    def say_and_log(self, text):
        self.log("NEXUS: " + text)
        self.speak(text)

    def show(self, page):
        if page == "home":
            self.home.tkraise()
        elif page == "security":
            self.security.tkraise()
        elif page == "study":
            self.study.tkraise()
        elif page == "news":
            self.news.tkraise()

    # ================= Monitoring =================
    def start_monitoring(self):
        if not psutil:
            self.toast.show("Missing psutil", "pip install psutil", "error")
            self.say_and_log("Please install psutil.")
            return
        self.monitoring = True
        self.security.set_status(True)
        self.show("security")
        self.toast.show("Monitoring ✅", "Enabled", "success")
        self.say_and_log("Security monitoring started.")

    def stop_monitoring(self):
        self.monitoring = False
        self.security.set_status(False)
        self.toast.show("Monitoring OFF", "Stopped", "warning")
        self.say_and_log("Monitoring stopped.")
        self.show("home")

    def update_monitor(self):
        if self.monitoring and psutil:
            cpu = psutil.cpu_percent()
            ram = psutil.virtual_memory().percent
            disk = psutil.disk_usage("C:\\").percent
            batt = "N/A"
            try:
                b = psutil.sensors_battery()
                if b:
                    batt = f"{int(b.percent)}%"
            except:
                pass
            self.security.update_stats(cpu, ram, disk, batt)
            self.security.add_activity(
                f"{datetime.now().strftime('%H:%M:%S')} CPU:{cpu:.0f}% RAM:{ram:.0f}% DISK:{disk:.0f}%"
            )
        self.root.after(2000, self.update_monitor)

    # ================= Study Mode =================
    def start_study_mode(self):
        self.study_mode = True
        self.show("study")
        self.toast.show("Study Mode ✅", "Activated", "warning")
        self.say_and_log("Study mode enabled.")

    def stop_study_mode(self):
        if self.study_mode:
            self.study_mode = False
            self.toast.show("Study Mode OFF ✅", "Deactivated", "success")
            self.say_and_log("Study mode disabled.")
            self.show("home")

    # ================= Open apps (smart prompt) =================
    def open_app(self, cmd):
        if self.study_mode:
            self.toast.show("Blocked 🚫", "Study mode active", "warning")
            self.say_and_log("Apps blocked in study mode.")
            return

        cmd = cmd.lower()

        if "youtube" in cmd:
            q = simpledialog.askstring("YouTube Search", "What should I search on YouTube?")
            if q:
                webbrowser.open(f"https://www.youtube.com/results?search_query={q}")
                self.toast.show("YouTube ✅", f"Searching: {q}", "success")
                self.say_and_log(f"Searching YouTube: {q}")
            return

        if "google" in cmd:
            q = simpledialog.askstring("Google Search", "What should I search on Google?")
            if q:
                webbrowser.open(f"https://www.google.com/search?q={q}")
                self.toast.show("Google ✅", f"Searching: {q}", "success")
                self.say_and_log(f"Searching Google: {q}")
            return

        apps = {
            "whatsapp": "https://web.whatsapp.com",
            "spotify": "https://open.spotify.com",
            "chrome": "start chrome"
        }

        for k in apps:
            if k in cmd:
                self.toast.show("Opening ✅", k, "info")
                self.say_and_log(f"Opening {k}")
                if apps[k].startswith("http"):
                    webbrowser.open(apps[k])
                else:
                    os.system(apps[k])
                return

        self.toast.show("Not Found", "App not configured", "error")
        self.say_and_log("Application not found.")

    # ================= Play Song =================
    def play_song(self, q):
        if self.study_mode:
            self.toast.show("Blocked 🚫", "Study mode active", "warning")
            self.say_and_log("Music blocked in study mode.")
            return
        if not q.strip():
            return
        webbrowser.open(f"https://www.youtube.com/results?search_query={q}")
        self.toast.show("Playing ✅", q, "success")
        self.say_and_log(f"Playing {q}")

    # ================= Weather =================
    def weather(self):
        if not requests:
            self.toast.show("Weather Error", "pip install requests", "error")
            self.say_and_log("Requests missing.")
            return
        try:
            data = requests.get(f"https://wttr.in/{CITY_WEATHER}?format=j1", timeout=6).json()
            temp = data["current_condition"][0]["temp_C"]
            desc = data["current_condition"][0]["weatherDesc"][0]["value"]
            self.toast.show(f"{CITY_WEATHER} Weather ✅", f"{temp}°C | {desc}", "info", duration=4500)
            self.say_and_log(f"{CITY_WEATHER} weather is {temp} degrees {desc}")
        except:
            self.toast.show("Weather Error", "Unable to fetch weather", "error")
            self.say_and_log("Unable to fetch weather.")

    # ================= News =================
    def latest_news(self):
        if not feedparser:
            self.toast.show("News Error", "pip install feedparser", "error")
            self.say_and_log("Feedparser missing.")
            return

        self.news.clear()
        self.show("news")
        self.toast.show("News ✅", "Loading latest headlines...", "info")
        self.say_and_log("Loading latest news.")

        feeds = {
            "Politics": "https://news.google.com/rss/search?q=politics+India&hl=en-IN&gl=IN&ceid=IN:en",
            "Bollywood": "https://news.google.com/rss/search?q=bollywood&hl=en-IN&gl=IN&ceid=IN:en",
            "Farmer": "https://news.google.com/rss/search?q=farmers+India&hl=en-IN&gl=IN&ceid=IN:en",
            "Lifestyle": "https://news.google.com/rss/search?q=lifestyle+India&hl=en-IN&gl=IN&ceid=IN:en",
        }

        for cat, url in feeds.items():
            parsed = feedparser.parse(url)
            self.news.add_card(f"===== {cat} =====", "", "", "")
            for entry in parsed.entries[:5]:
                src = entry.get("source", {}).get("title", "Google News")
                pub = entry.get("published", "")
                self.news.add_card(entry.title, src, entry.link, pub)

        self.toast.show("News Updated ✅", "Latest news loaded", "success")
        self.say_and_log("News updated successfully.")

    # ================= Find file/folder =================
    def get_drives(self):
        drives = []
        for letter in "CDEFGHIJKLMNOPQRSTUVWXYZ":
            d = f"{letter}:\\"
            if os.path.exists(d):
                drives.append(d)
        return drives

    def safe_open(self, path):
        try:
            os.startfile(path)
            return True
        except:
            return False

    def find_file(self, keyword):
        keyword = keyword.strip().lower()
        self.toast.show("Searching...", f"File: {keyword}", "info")
        self.say_and_log(f"Searching file: {keyword}")

        start = time.time()
        for base in self.get_drives():
            for root_dir, _, files in os.walk(base):
                if time.time() - start > 18:
                    break
                for f in files:
                    if keyword in f.lower():
                        path = os.path.join(root_dir, f)
                        if self.safe_open(path):
                            self.toast.show("File Opened ✅", f, "success")
                            self.say_and_log("File opened successfully.")
                            return
        self.toast.show("Not Found ❌", "File not found", "error")
        self.say_and_log("File not found.")

    def find_folder(self, keyword):
        keyword = keyword.strip().lower()
        self.toast.show("Searching...", f"Folder: {keyword}", "info")
        self.say_and_log(f"Searching folder: {keyword}")

        start = time.time()
        for base in self.get_drives():
            for root_dir, dirs, _ in os.walk(base):
                if time.time() - start > 18:
                    break
                for d in dirs:
                    if keyword in d.lower():
                        path = os.path.join(root_dir, d)
                        if self.safe_open(path):
                            self.toast.show("Folder Opened ✅", d, "success")
                            self.say_and_log("Folder opened successfully.")
                            return
        self.toast.show("Not Found ❌", "Folder not found", "error")
        self.say_and_log("Folder not found.")

    # ================= Backup ZIP =================
    def backup(self):
        folder = filedialog.askdirectory(title="Select Folder to Backup")
        if not folder:
            return

        backup_dir = os.path.join(os.getcwd(), "NEXUS_Backups")
        os.makedirs(backup_dir, exist_ok=True)

        zip_name = f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.zip"
        zip_path = os.path.join(backup_dir, zip_name)

        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
            for root_dir, _, files in os.walk(folder):
                for f in files:
                    full = os.path.join(root_dir, f)
                    arc = os.path.relpath(full, folder)
                    z.write(full, arc)

        self.toast.show("Backup ✅", zip_name, "success")
        self.say_and_log("Backup completed successfully.")

    # ================= Screenshot =================
    def screenshot(self):
        if not pyautogui:
            self.toast.show("Screenshot Error", "pip install pyautogui pillow", "error")
            self.say_and_log("Please install pyautogui and pillow.")
            return

        folder = os.path.join(os.getcwd(), "NEXUS_Screenshots")
        os.makedirs(folder, exist_ok=True)
        name = f"screenshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        path = os.path.join(folder, name)

        pyautogui.screenshot(path)
        self.toast.show("Screenshot ✅", name, "success")
        self.say_and_log("Screenshot saved successfully.")

   
    # ================= Restart / Shutdown =================
    def restart_pc(self):
        self.toast.show("Restart ⚠️", "PC restarting in 5 seconds", "warning")
        self.say_and_log("System restarting.")
        os.system("shutdown /r /t 5")

    def shutdown_pc(self):
        self.toast.show("Shutdown ⚠️", "PC shutting down in 5 seconds", "warning")
        self.say_and_log("System shutting down.")
        os.system("shutdown /s /t 5")

    # =====================================================
    # Pdf Generation 
    # =====================================================
    

    def save_pdf_story(self, folder, filename, title, content_paragraphs):
        os.makedirs(folder, exist_ok=True)
        filepath = f"{folder}/{filename}.pdf"

        doc = SimpleDocTemplate(filepath, pagesize=A4,
                                rightMargin=40, leftMargin=40,
                                topMargin=60, bottomMargin=40)

        story = []

        story.append(Paragraph(f"<b><font size=18>{title}</font></b>",
                               getSampleStyleSheet()['Title']))
        story.append(Spacer(1, 12))

        for para in content_paragraphs:
            story.append(Paragraph(para, getSampleStyleSheet()['Normal']))
            story.append(Spacer(1, 12))

        doc.build(story)

        self.toast.show("PDF Generated ✅", filename, "success")
        self.say_and_log(f"{filename} generated successfully.")
    # =====================================================
    # Medical_Report
    # =====================================================

    def create_medical_report(self):
        name = simpledialog.askstring("Medical Report", "Patient Name:")
        age = simpledialog.askstring("Medical Report", "Patient Age:")
        problem = simpledialog.askstring("Medical Report", "Medical Problem:")

        if not name or not age or not problem:
            return

        date = datetime.datetime.now().strftime("%d %B %Y")

        content = [
            f"<b>Patient Information</b><br/>Name: {name}<br/>Age: {age} Years<br/>Date: {date}",
            f"<b>History</b><br/>Patient reports {problem}.",
            "<b>Advice</b><br/>• Proper rest<br/>• Hydration<br/>• Medication as prescribed",
            "<b>Physician Signature:</b> ____________________"
        ]

        folder = "NEXUS_Reports/Medical"
        filename = f"Medical_Report_{name}_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}"

        self.save_pdf_story(folder, filename,
                            "MEDICAL EXAMINATION REPORT",
                            content)
        
    # =====================================================
    # Resume Builder
    # =====================================================
    def create_resume(self):
        full_name = simpledialog.askstring("Resume", "Full Name:")
        email = simpledialog.askstring("Resume", "Email:")
        phone = simpledialog.askstring("Resume", "Phone:")
        skills = simpledialog.askstring("Resume", "Skills:")

        if not full_name or not email:
            return

        content = [
            f"<b>Name:</b> {full_name}<br/><b>Email:</b> {email}<br/><b>Phone:</b> {phone}",
            f"<b>Skills</b><br/>{skills}"
        ]

        folder = "NEXUS_Reports/Resume"
        filename = f"Resume_{full_name}_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}"

        self.save_pdf_story(folder, filename,
                            f"RESUME - {full_name}",
                            content)
        
        # ================= Research =================
    def research_topic(self, topic):
        if not topic.strip():
            topic = simpledialog.askstring("Research Topic", "Enter topic:")
            if not topic:
                return

        url = f"https://www.google.com/search?q={topic.replace(' ', '+')}"
        webbrowser.open(url)

        self.toast.show("Research 🔍", f"Searching: {topic}", "info")
        self.say_and_log(f"Researching {topic}")





    # =====================================================
    # APP GENERATOR
    # =====================================================
    def write_and_open(self, filename, code, name):
        filename = filename.replace(".py", ".pyw")

        with open(filename, "w", encoding="utf-8") as f:
            f.write(code)

        self.toast.show("App Created", name)
        self.say(f"{name} created successfully")

        subprocess.Popen([sys.executable.replace("python.exe", "pythonw.exe"), filename])

    def create_calculator(self):
        code = """
import tkinter as tk
root=tk.Tk()
root.title("Calculator")
root.geometry("400x500")
entry=tk.Entry(root,font=("Arial",22))
entry.pack(fill="x",padx=10,pady=10)
def click(v): entry.insert(tk.END,v)
def calc():
    try:
        entry.delete(0,tk.END)
        entry.insert(0,str(eval(entry.get())))
    except: entry.insert(0,"Error")
buttons=["7","8","9","/","4","5","6","*","1","2","3","-","0",".","=","+"]
frame=tk.Frame(root); frame.pack()
r=c=0
for b in buttons:
    cmd=lambda x=b: calc() if x=="=" else click(x)
    tk.Button(frame,text=b,width=5,height=2,font=("Arial",18),command=cmd).grid(row=r,column=c)
    c+=1
    if c>3:c=0;r+=1
root.mainloop()
"""
        self.write_and_open("calculator_app.py", code, "Calculator App")

    def create_quiz(self):
        code = """
import tkinter as tk
questions=[("2+2?","4"),("5*3?","15")]
i=0;score=0
root=tk.Tk();root.geometry("400x300")
q=tk.Label(root,font=("Arial",16));q.pack(pady=20)
ans=tk.Entry(root);ans.pack()
def next_q():
 global i,score
 if ans.get()==questions[i][1]: score+=1
 i+=1
 if i<len(questions):
  q.config(text=questions[i][0]); ans.delete(0,tk.END)
 else:
  q.config(text=f"Score: {score}/{len(questions)}")
tk.Button(root,text="Next",command=next_q).pack(pady=10)
q.config(text=questions[0][0])
root.mainloop()
"""
        self.write_and_open("quiz_app.py", code, "Quiz App")

    def create_stopwatch(self):
        code = """
import tkinter as tk,time
root=tk.Tk();root.geometry("400x200")
label=tk.Label(root,text="00",font=("Arial",30));label.pack()
start=time.time()
def update():
 label.config(text=str(int(time.time()-start)))
 root.after(1000,update)
update()
root.mainloop()
"""
        self.write_and_open("stopwatch_app.py", code, "Stopwatch App")

    def create_text_editor(self):
        code = """
import tkinter as tk
from tkinter import filedialog
root=tk.Tk();root.geometry("600x400")
text=tk.Text(root);text.pack(fill="both",expand=True)
def save():
 file=filedialog.asksaveasfilename(defaultextension=".txt")
 if file:
  with open(file,"w") as f:f.write(text.get("1.0",tk.END))
tk.Button(root,text="Save",command=save).pack()
root.mainloop()
"""
        self.write_and_open("text_editor_app.py", code, "Text Editor")

    def create_password(self):
        code = """
import tkinter as tk,random,string
root=tk.Tk();root.geometry("300x200")
def gen():
 p=''.join(random.choices(string.ascii_letters+string.digits,k=12))
 lbl.config(text=p)
tk.Button(root,text="Generate",command=gen).pack(pady=20)
lbl=tk.Label(root,font=("Arial",14));lbl.pack()
root.mainloop()
"""
        self.write_and_open("password_app.py", code, "Password Generator")

    # =====================================================
    # COMMAND ROUTER
    # =====================================================
    def run_command(self, cmd):
        cmd = cmd.lower().strip()
        self.entry.delete(0, tk.END)

        if "create calculator" in cmd:
            self.create_calculator()
        elif "create quiz" in cmd:
            self.create_quiz()
        elif "create stopwatch" in cmd:
            self.create_stopwatch()
        elif "create text editor" in cmd:
            self.create_text_editor()
        elif "create password" in cmd:
            self.create_password()
        elif "weather" in cmd:
            webbrowser.open("https://www.google.com/search?q=weather")
        elif "youtube" in cmd:
            webbrowser.open("https://youtube.com")
        elif "shutdown" in cmd:
            os.system("shutdown /s /t 5")
        elif "restart" in cmd:
            os.system("shutdown /r /t 5")
        elif "create medical report" in cmd:
            self.create_medical_report()

        elif "create resume" in cmd:
            self.create_resume()
        elif "research" in cmd:
            topic = cmd.replace("research", "").strip()
            self.research_topic(topic)

   
        else:
            self.toast.show("Unknown Command", "Command not recognized")
            self.say_and_log("Command not recognized")


    # =====================================================
    # VOICE LISTENER
    # =====================================================
    def start_voice_listener(self):
        if not sr:
            return

        def listen():
            r = sr.Recognizer()
            mic = sr.Microphone()
            while True:
                with mic as source:
                    audio = r.listen(source)
                try:
                    cmd = r.recognize_google(audio)
                    self.run_command(cmd)
                except:
                    pass

        threading.Thread(target=listen, daemon=True).start()

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    NexusFinalSystem().run()
