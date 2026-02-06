import tkinter as tk
from tkinter import font, simpledialog, messagebox

class BasketballScoreboard:
    def __init__(self, root):
        self.root = root
        self.root.title("Basketball Scoreboard Pro (Hotkeys Edition)")
        self.root.configure(bg='black')
        
        # --- Full Screen Mode ---
        self.root.attributes('-fullscreen', True)
        
        # --- Keyboard Shortcuts (คีย์ลัด) ---
        self.root.bind("<Escape>", self.close_app)      # กด Esc ปิดโปรแกรม
        self.root.bind('<space>', lambda e: self.toggle_timer()) # กด Spacebar จับเวลา
        self.root.bind('1', lambda e: self.reset_shot_clock(14)) # กด 1 รีเซ็ต 14 วิ
        self.root.bind('2', lambda e: self.reset_shot_clock(24)) # กด 2 รีเซ็ต 24 วิ

        # ตัวแปรระบบ
        self.time_left = 600  # 10 นาที
        self.shot_clock_time = 24
        self.is_running = False
        self.current_quarter = 1
        
        # ตัวแปรคะแนน และ ชื่อทีม
        self.home_score = 0
        self.guest_score = 0
        self.home_name = "HOME"
        self.guest_name = "GUEST"

        self.create_widgets()
        self.update_clock()

    def create_widgets(self):
        # Fonts
        score_font = font.Font(family='Helvetica', size=160, weight='bold')
        timer_font = font.Font(family='Helvetica', size=130, weight='bold')
        shot_clock_font = font.Font(family='Helvetica', size=80, weight='bold')
        label_font = font.Font(family='Helvetica', size=30, weight='bold')
        btn_font = font.Font(family='Helvetica', size=14, weight='bold')
        team_name_font = font.Font(family='Helvetica', size=40, weight='bold')

        # --- Frames Layout ---
        main_frame = tk.Frame(self.root, bg='black')
        main_frame.pack(expand=True, fill='both', padx=50, pady=20)

        # 1. Score Section
        score_frame = tk.Frame(main_frame, bg='black')
        score_frame.pack(fill='both', expand=True)

        # --- HOME TEAM (Left) ---
        home_frame = tk.Frame(score_frame, bg='black')
        home_frame.pack(side='left', expand=True, fill='both')

        # Home Name
        self.lbl_home_name = tk.Label(home_frame, text=self.home_name, fg="#ff3333", bg='black', font=team_name_font, cursor="hand2")
        self.lbl_home_name.pack(pady=(0, 20))
        self.lbl_home_name.bind("<Button-1>", lambda e: self.edit_name("home"))

        # Home Score
        self.lbl_home_score = tk.Label(home_frame, text="0", fg="#ff3333", bg='black', font=score_font, cursor="hand2")
        self.lbl_home_score.pack()
        self.lbl_home_score.bind("<Button-1>", lambda e: self.manual_edit_score("home"))

        # Home Buttons
        self.create_score_buttons(home_frame, "home", btn_font)


        # --- CENTER (Timer) ---
        center_frame = tk.Frame(score_frame, bg='black')
        center_frame.pack(side='left', expand=True, padx=20)

        tk.Label(center_frame, text="TIME", fg='white', bg='black', font=("Helvetica", 20)).pack()
        
        # Timer
        self.lbl_timer = tk.Label(center_frame, text="10:00", fg='#00ff00', bg='black', font=timer_font, cursor="hand2")
        self.lbl_timer.pack()
        self.lbl_timer.bind("<Button-1>", self.edit_game_time) 
        
        # Quarter
        self.lbl_quarter = tk.Label(center_frame, text="Q1", fg='yellow', bg='black', font=label_font, cursor="hand2")
        self.lbl_quarter.pack(pady=10)
        self.lbl_quarter.bind("<Button-1>", self.edit_quarter_manual)

        # Shot Clock
        tk.Label(center_frame, text="SHOT CLOCK", fg='gray', bg='black', font=("Helvetica", 16)).pack(pady=(20,0))
        self.lbl_shot_clock = tk.Label(center_frame, text="24", fg='red', bg='black', font=shot_clock_font, cursor="hand2")
        self.lbl_shot_clock.pack()
        self.lbl_shot_clock.bind("<Button-1>", self.manual_edit_shot_clock)


        # --- GUEST TEAM (Right) ---
        guest_frame = tk.Frame(score_frame, bg='black')
        guest_frame.pack(side='left', expand=True, fill='both')

        # Guest Name
        self.lbl_guest_name = tk.Label(guest_frame, text=self.guest_name, fg="#3333ff", bg='black', font=team_name_font, cursor="hand2")
        self.lbl_guest_name.pack(pady=(0, 20))
        self.lbl_guest_name.bind("<Button-1>", lambda e: self.edit_name("guest"))

        # Guest Score
        self.lbl_guest_score = tk.Label(guest_frame, text="0", fg="#3333ff", bg='black', font=score_font, cursor="hand2")
        self.lbl_guest_score.pack()
        self.lbl_guest_score.bind("<Button-1>", lambda e: self.manual_edit_score("guest"))

        # Guest Buttons
        self.create_score_buttons(guest_frame, "guest", btn_font)


        # 2. Control Section (Buttons)
        control_frame = tk.Frame(main_frame, bg='#222')
        control_frame.pack(fill='x', pady=20, ipady=15)

        tk.Button(control_frame, text="START / STOP (Space)", command=self.toggle_timer, bg='white', font=btn_font, width=20).pack(side='left', padx=30)
        
        tk.Button(control_frame, text="RESET Q (10m)", command=self.reset_quarter, bg='gray', fg='white', font=btn_font).pack(side='left', padx=10)
        tk.Button(control_frame, text="NEXT Q", command=self.next_quarter, bg='gray', fg='white', font=btn_font).pack(side='left', padx=10)

        # Shot Clock Controls
        tk.Button(control_frame, text="RESET 24s (Key '2')", command=lambda: self.reset_shot_clock(24), bg='orange', font=btn_font).pack(side='right', padx=30)
        tk.Button(control_frame, text="RESET 14s (Key '1')", command=lambda: self.reset_shot_clock(14), bg='orange', font=btn_font).pack(side='right', padx=10)

        # Hint Label
        tk.Label(self.root, text="HOTKEYS: [Space]=Start/Stop  |  [1]=Reset 14s  |  [2]=Reset 24s  |  [Esc]=Quit", fg='#888', bg='black', font=("Helvetica", 12)).place(x=20, y=10)

    def create_score_buttons(self, parent, team_type, b_font):
        btn_frame = tk.Frame(parent, bg='black')
        btn_frame.pack(pady=30)
        
        tk.Button(btn_frame, text="+1", command=lambda: self.add_score(team_type, 1), font=b_font, width=5, bg='#333', fg='white').pack(side='left', padx=5)
        tk.Button(btn_frame, text="+2", command=lambda: self.add_score(team_type, 2), font=b_font, width=5, bg='#333', fg='white').pack(side='left', padx=5)
        tk.Button(btn_frame, text="+3", command=lambda: self.add_score(team_type, 3), font=b_font, width=5, bg='#333', fg='white').pack(side='left', padx=5)
        tk.Button(btn_frame, text="-1", command=lambda: self.add_score(team_type, -1), font=b_font, width=5, bg='red', fg='white').pack(side='left', padx=5)

    # --- Logic Functions ---

    def close_app(self, event=None):
        self.root.destroy()

    def toggle_timer(self):
        self.is_running = not self.is_running

    def update_clock(self):
        if self.is_running:
            if self.time_left > 0:
                self.time_left -= 1
            else:
                self.is_running = False
            
            if self.shot_clock_time > 0 and self.time_left > 0:
                self.shot_clock_time -= 1
                # shot clock logic
                if self.shot_clock_time <= 5: self.lbl_shot_clock.config(fg='red')
                else: self.lbl_shot_clock.config(fg='red')

        mins, secs = divmod(self.time_left, 60)
        self.lbl_timer.config(text=f"{mins:02}:{secs:02}")
        
        if self.shot_clock_time > self.time_left: self.lbl_shot_clock.config(text="")
        else: self.lbl_shot_clock.config(text=f"{self.shot_clock_time}")

        self.root.after(1000, self.update_clock)

    def reset_quarter(self):
        self.is_running = False
        self.time_left = 600
        self.shot_clock_time = 24
        self.update_display()

    def next_quarter(self):
        self.current_quarter += 1
        if self.current_quarter > 4: self.current_quarter = 1
        self.lbl_quarter.config(text=f"Q{self.current_quarter}")
        self.reset_quarter()

    def reset_shot_clock(self, seconds):
        self.shot_clock_time = seconds
        self.lbl_shot_clock.config(text=f"{seconds}")

    def add_score(self, team, points):
        if team == "home":
            self.home_score += points
            if self.home_score < 0: self.home_score = 0
            self.lbl_home_score.config(text=str(self.home_score))
        else:
            self.guest_score += points
            if self.guest_score < 0: self.guest_score = 0
            self.lbl_guest_score.config(text=str(self.guest_score))
            
    def update_display(self):
        mins, secs = divmod(self.time_left, 60)
        self.lbl_timer.config(text=f"{mins:02}:{secs:02}")
        self.lbl_shot_clock.config(text=f"{self.shot_clock_time}")

    # --- EDIT FUNCTIONS ---

    def edit_name(self, team):
        self.is_running = False
        curr_name = self.home_name if team == "home" else self.guest_name
        new_name = simpledialog.askstring("Edit Name", f"Enter new name for {team.upper()}:", parent=self.root, initialvalue=curr_name)
        if new_name:
            if team == "home":
                self.home_name = new_name
                self.lbl_home_name.config(text=new_name)
            else:
                self.guest_name = new_name
                self.lbl_guest_name.config(text=new_name)

    def manual_edit_score(self, team):
        self.is_running = False
        current_val = self.home_score if team == "home" else self.guest_score
        new_score = simpledialog.askinteger("Edit Score", f"Enter score for {team}:", parent=self.root, initialvalue=current_val)
        if new_score is not None:
            if team == "home":
                self.home_score = new_score
                self.lbl_home_score.config(text=str(self.home_score))
            else:
                self.guest_score = new_score
                self.lbl_guest_score.config(text=str(self.guest_score))

    def edit_game_time(self, event=None):
        self.is_running = False
        mins, secs = divmod(self.time_left, 60)
        curr_str = f"{mins:02}:{secs:02}"
        new_time_str = simpledialog.askstring("Edit Time", "Enter time (mm:ss):", parent=self.root, initialvalue=curr_str)
        if new_time_str:
            try:
                m, s = map(int, new_time_str.split(':'))
                self.time_left = m * 60 + s
                self.update_display()
            except ValueError:
                messagebox.showerror("Error", "Invalid format! Please use mm:ss")

    def edit_quarter_manual(self, event=None):
        self.is_running = False
        new_q = simpledialog.askstring("Edit Quarter", "Enter Quarter (e.g., Q2, OT):", parent=self.root, initialvalue=self.lbl_quarter.cget("text"))
        if new_q:
            if new_q.isdigit(): new_q = "Q" + new_q
            self.lbl_quarter.config(text=new_q)

    def manual_edit_shot_clock(self, event=None):
        self.is_running = False
        new_shot = simpledialog.askinteger("Edit Shot Clock", "Enter seconds:", parent=self.root, initialvalue=self.shot_clock_time)
        if new_shot is not None:
            self.shot_clock_time = new_shot
            self.lbl_shot_clock.config(text=str(self.shot_clock_time))

if __name__ == "__main__":
    root = tk.Tk()
    app = BasketballScoreboard(root)
    root.mainloop()