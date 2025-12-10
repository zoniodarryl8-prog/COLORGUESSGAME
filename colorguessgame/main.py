from tkinter import *
from tkinter import messagebox
import random
import pygame

from color_data import COLOR_OPTIONS, color_data
from players_data import players_data, global_high_score, save_data, update_player, update_global_high, load_data
load_data() # Load data when starting

#2. GAME CONFIGURATION
DIFFICULTIES = ["Easy", "Intermediate", "Hard"]
HIGH_SCORE_THRESHOLD = 10
last_finished_player = None

# 3. COLORS / STYLING
BG_COLOR = "#4A90E2"
ACCENT_COLOR = "#FFD700"
TEXT_COLOR = "#FFFFFF"
INPUT_BG = "#F0F0F0"
BUTTON_COLOR = "#FFA07A"
SUCCESS_COLOR = "#32CD32"
ERROR_COLOR = "#FF6347"
MINT_COLOR = "#87CEEB"
FEEDBACK_GOOD = "#32CD32"
FEEDBACK_BAD = "#FF6347"

DARK_TEXT_COLORS = [
    "#8B0000", "#006400", "#00008B", "#800080",
    "#556B2F", "#4B0082", "#333333", "#8B4513"
]

def ensure_highscore_structure(): pass # Placeholder/Deprecated

#  GAME CLASS
class ColorGame:
    def __init__(self):
        self.window = Tk()
        self.window.title("Color Matching Game")
        self.window.configure(bg=BG_COLOR)
        self.window.attributes('-fullscreen', True)
        self.screen_width = self.window.winfo_screenwidth()
        self.screen_height = self.window.winfo_screenheight()
        self.window.bind("<Escape>", lambda e: self.exit_fullscreen_mode())

        # Instance Variables
        self.username = ""
        self.score = 0
        self.time_left = 60
        self.round_number = 0
        self.current_round = {}
        self.timer_started = False
        self.rounds_this_game = []
        self.feedback_label = None
        self.available_colors = []
        self.first_click = True
        self.main_menu_music_playing = False
        self.difficulty = "Easy"
        self.game_menu_frame = None

        # PYGAME INITIALIZATION
        self.sound_enabled = False
        try:
            pygame.mixer.init()
            self.sound_enabled = True
        except Exception:
            print("Pygame mixer init failed.")

        class _Dummy:
            def play(self): pass

        if self.sound_enabled:
            try:
                self.hit_sound = pygame.mixer.Sound("correct.mp3")
                self.miss_sound = pygame.mixer.Sound("wrong.mp3")
                self.win_music = "yehey.mp3"
                self.almost_music = "1210.mp3"
            except Exception:
                self.hit_sound = self.miss_sound = _Dummy()
                self.win_music = self.almost_music = None
                self.sound_enabled = False
        else:
            self.hit_sound = self.miss_sound = _Dummy()
            self.win_music = self.almost_music = None

        self.show_login_screen()
        self.window.mainloop()

    #  UTILITY
    def clear(self):
        for widget in self.window.winfo_children():
            widget.destroy()

    def exit_fullscreen_mode(self):
        self.window.attributes('-fullscreen', False)

    #  LOGIN SCREEN
    def show_login_screen(self):
        self.clear()
        container_frame = Frame(self.window, bg=BG_COLOR)
        container_frame.pack(fill=BOTH, expand=True)

        try:
            self.login_bg = PhotoImage(file="login.png")
            bg_label = Label(container_frame, image=self.login_bg)
            bg_label.place(x=0, y=0, relwidth=1, relheight=1)
            bg_label.lower()
        except Exception:
            pass

        if self.sound_enabled and not self.main_menu_music_playing:
            try:
                pygame.mixer.music.load("Sinema.mp3")
                pygame.mixer.music.play(-1)
            except Exception:
                pass
            self.main_menu_music_playing = True

        self.player_high_label = Label(container_frame, text="", font=("Arial Black", 20, "bold"),
                                       bg=BG_COLOR, fg=ACCENT_COLOR)
        self.player_high_label.pack(pady=(420, 10))

        Label(container_frame, text="Enter your player name:", font=("Arial Black", 16),
              bg=BG_COLOR, fg=TEXT_COLOR).pack()
        self.name_entry = Entry(container_frame, font=("Arial Black", 20),
                                bg=INPUT_BG, fg=ACCENT_COLOR, justify='center')
        self.name_entry.pack(pady=8)
        self.name_entry.focus()

        Button(container_frame, text="Start Game", font=("Arial Black", 18, "bold"),
               bg=BUTTON_COLOR, fg=TEXT_COLOR,
               padx=25, pady=10,
               command=self.proceed_to_difficulty).pack(pady=10)

        Button(container_frame, text="Leaderboard", font=("Arial Black", 18, "bold"),
               bg=ACCENT_COLOR, fg=BG_COLOR,
               padx=25, pady=10,
               command=self.show_leaderboard).pack(pady=10)

        Button(container_frame, text="Instructions", font=("Arial Black", 18, "bold"),
               bg=MINT_COLOR, fg=TEXT_COLOR,
               padx=25, pady=10,
               command=lambda: self.show_instructions(from_game=False)).pack(pady=10)

        self.name_entry.bind("<FocusOut>", lambda e: self.update_player_high_label())
        self.name_entry.bind("<KeyRelease>", lambda e: self.update_player_high_label())

    def update_player_high_label(self):
        name = self.name_entry.get().strip()
        if not name or name not in players_data:
            self.player_high_label.config(text="")
            return
        hs_dict = players_data.get(name, {}).get("high_score", {d: 0 for d in DIFFICULTIES})

        overall = max(hs_dict.get(d, 0) for d in DIFFICULTIES)
        per = " | ".join([f"{d[0]}:{hs_dict.get(d, 0)}" for d in DIFFICULTIES])
        self.player_high_label.config(text=f"Overall Best: {overall}  ({per})")

    #  DIFFICULTY SCREEN
    def proceed_to_difficulty(self):
        self.username = self.name_entry.get().strip()
        if not self.username:
            messagebox.showwarning("Error", "Please enter a name!")
            return
        if self.username not in players_data:
            players_data[self.username] = {"high_score": {d: 0 for d in DIFFICULTIES}, "rounds": []}
            save_data()
        ensure_highscore_structure()
        self.choose_difficulty()

    def choose_difficulty(self):
        self.clear()
        container_frame = Frame(self.window, bg=BG_COLOR)
        container_frame.pack(fill=BOTH, expand=True)
        try:
            self.login_bg = PhotoImage(file="ballpen.png")
            Label(container_frame, image=self.login_bg).place(x=0, y=0, relwidth=1, relheight=1)
        except Exception:
            pass

        Label(container_frame, text="Select Difficulty", font=("Arial Black", 30, "bold"),
              bg=BG_COLOR, fg=ACCENT_COLOR).pack(pady=80)

        def set_difficulty(diff):
            self.difficulty = diff
            self.available_colors = [c for c, v in color_data.items() if diff in v.get("difficulty", ["Easy"])]
            if not self.available_colors:
                self.available_colors = list(COLOR_OPTIONS.keys())
            random.shuffle(self.available_colors)
            self.time_left = 60 if diff == "Easy" else 45 if diff == "Intermediate" else 30
            self.score = 0
            self.round_number = 0
            self.rounds_this_game = []
            self.first_click = False
            self.timer_started = False
            self.show_game_screen()
            self.start_game_rounds()

        for diff in DIFFICULTIES:
            Button(container_frame, text=diff, font=("Arial Black", 30, "bold"),
                   bg=BUTTON_COLOR, fg=TEXT_COLOR, command=lambda d=diff: set_difficulty(d)).pack(pady=5)

    #  GAME SCREEN
    def show_game_screen(self):
        self.clear()
        self.feedback_label = None
        game_container = Frame(self.window, bg=BG_COLOR)
        game_container.pack(fill=BOTH, expand=True)

        try:
            self.game_bg = PhotoImage(file="rainbow.png")
            bg_label = Label(game_container, image=self.game_bg)
            bg_label.place(x=0, y=0, relwidth=1, relheight=1)
        except Exception:
            pass

        Label(game_container, text="Guess the name of the color displayed.",
              font=("Arial Black", 24), bg=BG_COLOR, fg=ACCENT_COLOR).pack(pady=100)

        self.timer_label = Label(game_container, text=f"Time Left: {self.time_left}s",
                                 font=("Arial Black", 21), bg=BG_COLOR, fg=TEXT_COLOR)
        self.timer_label.pack()

        self.score_label = Label(game_container, text=f"Score: {self.score}",
                                 font=("Arial Black", 20), bg=BG_COLOR, fg=TEXT_COLOR)
        self.score_label.pack(pady=5)

        self.color_box = Label(game_container, text="", width=15, height=6,
                               font=("Arial Black", 24, "bold"), bg="#000000",
                               bd=3, relief=SOLID, highlightthickness=0)
        self.color_box.pack(pady=30)

        if not self.feedback_label:
            self.feedback_label = Label(game_container, text="", font=("Arial Black", 24, "bold"), bg=BG_COLOR)
            self.feedback_label.place_forget()

        self.choice_frame = Frame(game_container, bg=BG_COLOR)
        self.choice_frame.pack()

        self.menu_button = Button(game_container, text="Menu", font=("Arial Black", 14, "bold"),
                                  bg=MINT_COLOR, fg=TEXT_COLOR, command=self.toggle_game_menu)
        self.menu_button.place(x=20, y=20)

        #  GAME LOGIC

    def start_game_rounds(self):
        self.score = 0
        self.time_left = 60 if self.difficulty == "Easy" else 45 if self.difficulty == "Intermediate" else 30
        self.round_number = 0
        self.rounds_this_game = []
        self.first_click = False
        self.timer_started = False
        self.remaining_colors = self.available_colors.copy()
        random.shuffle(self.remaining_colors)
        self.next_round()
        self.timer_label.config(text=f"Time Left: {self.time_left}s", fg=TEXT_COLOR)

    def next_round(self):
        self.round_number += 1
        for widget in self.choice_frame.winfo_children():
            widget.destroy()
        if not self.remaining_colors:
            self.remaining_colors = self.available_colors.copy()
            random.shuffle(self.remaining_colors)

        color_name = self.remaining_colors.pop()
        color_value = COLOR_OPTIONS.get(color_name, "#000000")
        self.current_round = {"round": self.round_number,
                              "correct_color": color_name, "choices": []}

        self.color_box.config(bg=color_value)

        if color_name in color_data and color_data[color_name].get("choices"):
            choices = color_data[color_name]["choices"]
        else:
            choices = [color_name]
            while len(choices) < 4:
                rnd = random.choice(list(COLOR_OPTIONS.keys()))
                if rnd not in choices:
                    choices.append(rnd)
            random.shuffle(choices)

        for c in choices:
            text_color = random.choice(DARK_TEXT_COLORS)
            self.current_round["choices"].append({"text": c, "text_color": text_color})

            btn = Button(self.choice_frame, text=c, font=("Arial Black", 18, "bold"),
                         fg=text_color, bg=INPUT_BG, relief=RAISED, width=20, cursor="hand2",
                         activebackground=SUCCESS_COLOR, activeforeground=TEXT_COLOR)

            btn.config(command=lambda col=c, b=btn: self.check_answer(col, b))
            btn.pack(side=LEFT, padx=10)

    def check_answer(self, selected_color, button_widget):
        if not self.timer_started:
            self.timer_started = True
            self.update_timer()
        correct = selected_color == self.current_round["correct_color"]
        if correct:
            self.score += 1
            if self.sound_enabled:
                try: self.hit_sound.play()
                except: pass
        else:
            self.score = max(0, self.score - 1)
            if self.sound_enabled:
                try: self.miss_sound.play()
                except: pass

        self.score_label.config(text=f"Score: {self.score}", fg=TEXT_COLOR)
        self.rounds_this_game.append({
            "round": self.round_number,
            "color_to_guess": self.current_round["correct_color"],
            "choice_selected": selected_color,
            "correct": correct
        })
        self.window.update_idletasks()

        self.animate_feedback(self.window.winfo_width() // 2, self.window.winfo_height() // 2)

    def animate_feedback(self, x, y, step=0):
        total_steps = 20
        step_duration_ms = 40
        vertical_move_per_step = 4

        x_pos = self.color_box.winfo_rootx() + self.color_box.winfo_width() // 2 - self.window.winfo_rootx()
        y_start = self.color_box.winfo_rooty() - 20 - self.window.winfo_rooty()

        if step < total_steps:
            self.feedback_label.config(text="+1" if self.rounds_this_game[-1]["correct"] else "-1",
                                       fg=FEEDBACK_GOOD if self.rounds_this_game[-1]["correct"] else FEEDBACK_BAD)
            self.feedback_label.place(x=x_pos, y=y_start - step * vertical_move_per_step, anchor=CENTER)
            self.window.after(step_duration_ms, lambda: self.animate_feedback(x, y, step + 1))
        else:
            self.feedback_label.place_forget()
            self.feedback_label.config(text="")
            self.window.update_idletasks()
            if self.timer_started:
                self.next_round()

    def update_timer(self):
        if self.timer_started:
            if self.time_left > 0:
                fg = ERROR_COLOR if self.time_left <= 10 else TEXT_COLOR
                self.timer_label.config(text=f"Time Left: {self.time_left}s", fg=fg)
                self.time_left -= 1
                self.window.after(1000, self.update_timer)
            else:
                self.timer_label.config(text="Time Left: 0s", fg=ERROR_COLOR)
                self.end_game()

    #  END GAME / CONGRATS
    def end_game(self):
        self.timer_started = False
        if self.sound_enabled:
            try: pygame.mixer.music.stop()
            except: pass

        for r in self.rounds_this_game:
            try: update_player(self.username, r, self.score, self.difficulty)
            except Exception as e: print(f"Warning: update_player failed: {e}")

        hs_dict = players_data.setdefault(self.username, {}).setdefault("high_score", {d: 0 for d in DIFFICULTIES})
        prev = hs_dict.get(self.difficulty, 0)
        if self.score > prev: hs_dict[self.difficulty] = self.score

        overall_high = max(hs_dict.get(d, 0) for d in DIFFICULTIES)

        try: update_global_high(self.username, overall_high)
        except Exception as e: print(f"Warning: update_global_high failed: {e}")
        try: save_data()
        except Exception as e: print("Warning: save_data() failed:", e)

        global last_finished_player
        last_finished_player = self.username
        self.show_congrats_window()

    def show_congrats_window(self):
        win = Toplevel(self.window)
        win.title("🎉 Game Result 🎉")
        win.geometry("500x320")
        win.configure(bg=BG_COLOR)
        win.resizable(False, False)

        if self.sound_enabled:
            try: pygame.mixer.music.stop()
            except: pass
            try:
                music_file = self.win_music if self.score >= HIGH_SCORE_THRESHOLD else self.almost_music
                if music_file: pygame.mixer.music.load(music_file); pygame.mixer.music.play()
            except: print("Result music not found.")

        Label(win, text="🎉 NEW HIGH SCORE! 🎉" if self.score >= HIGH_SCORE_THRESHOLD else "🎯 Almost There!",
              font=("Arial Black", 26, "bold"), bg=BG_COLOR,
              fg=ACCENT_COLOR if self.score >= HIGH_SCORE_THRESHOLD else TEXT_COLOR).pack(pady=20)

        Label(win, text=f"Your Score: {self.score} ({self.difficulty})", font=("Arial Black", 24, "bold"),
              bg=BG_COLOR, fg="#00008B" if self.score >= HIGH_SCORE_THRESHOLD else TEXT_COLOR).pack(pady=10)

        Button(win, text="Play Again", font=("Arial Black", 16, "bold"), bg=BUTTON_COLOR, fg=TEXT_COLOR,
               padx=20, pady=5,
               command=lambda: [self.sound_enabled and pygame.mixer.music.stop(),
                                setattr(self, 'main_menu_music_playing', False),
                                win.destroy(), self.show_login_screen()]).pack(pady=15)
        Button(win, text="View Leaderboard", font=("Arial Black", 14, "bold"), bg=MINT_COLOR, fg=TEXT_COLOR,
               command=lambda: [win.destroy(), self.show_leaderboard()]).pack()

    #  INSTRUCTIONS SCREEN
    def show_instructions(self, from_game=False):
        self.clear()

        container_frame = Frame(self.window, bg=BG_COLOR)
        container_frame.pack(fill=BOTH, expand=True)

        try:
            self.instruction_bg = PhotoImage(file="instructions.png")
            Label(container_frame, image=self.instruction_bg).place(x=0, y=0, relwidth=1, relheight=1)
        except Exception:
            Label(container_frame, text="INSTRUCTIONS", font=("Arial Black", 30, "bold"),
                  bg=BG_COLOR, fg=ACCENT_COLOR).pack(pady=50)

            instructions_text = (
                "1. Game Objective: Match the name of the color shown in the box "
                "with the actual color of the box background.\n\n"
                "2. Scoring: Get +1 point for a correct answer, and -1 point "
                "for a wrong answer.\n\n"
                "3. Timer: You have limited time (30s/45s/60s depending on difficulty) "
                "to answer as many rounds as possible.\n\n"
                "4. Difficulty: Choose Easy, Intermediate, or Hard to change the "
                "time limit and the complexity of the color names."
            )
            Label(container_frame, text=instructions_text, font=("Arial", 16),
                  bg=BG_COLOR, fg=TEXT_COLOR, justify=LEFT, wraplength=self.screen_width - 100).pack(pady=20, padx=50)

        # Back button logic
        if from_game:
            # If coming from the in-game menu, back goes to the game menu state.
            Button(container_frame, text="Back", font=("Arial Black", 16, "bold"),
                   bg=BUTTON_COLOR, fg=TEXT_COLOR,
                   command=self.restore_game_and_menu).pack(pady=20)
        else:
            # If coming from the Login Screen, back goes to the Login Screen.
            Button(container_frame, text="Back", font=("Arial Black", 16, "bold"),
                   bg=BUTTON_COLOR, fg=TEXT_COLOR,
                   command=self.show_login_screen).pack(pady=20)

    #  LEADERBOARD
    def show_leaderboard(self):
        self.clear()

        container_frame = Frame(self.window, bg=BG_COLOR)
        container_frame.pack(fill=BOTH, expand=True)

        Label(container_frame, text="Leaderboard", font=("Arial Black", 26, "bold"),
              bg=BG_COLOR, fg=ACCENT_COLOR).pack(pady=12)

        btn_frame = Frame(container_frame, bg=BG_COLOR)
        btn_frame.pack(pady=5)

        for d in DIFFICULTIES:
            Button(btn_frame, text=d, font=("Arial Black", 14, "bold"),
                   bg=BUTTON_COLOR, fg=TEXT_COLOR, padx=12, pady=6,
                   command=lambda diff=d: self.display_leaderboard_for(diff)).pack(side=LEFT, padx=8)

        self.lb_area = Frame(container_frame, bg=BG_COLOR)
        self.lb_area.pack(pady=12, fill=BOTH, expand=True)

        Button(container_frame, text="Back", font=("Arial Black", 16, "bold"),
               bg=BUTTON_COLOR, fg=TEXT_COLOR,
               command=self.show_login_screen).pack(pady=12)

        self.display_leaderboard_for("Easy")

    def display_leaderboard_for(self, difficulty):
        for widget in self.lb_area.winfo_children(): widget.destroy()

        Label(self.lb_area, text=f"{difficulty.upper()} HIGH SCORES", font=("Arial Black", 20, "bold"),
              bg=BG_COLOR, fg=ACCENT_COLOR).pack(pady=8)

        leaderboard_list = [(player, data.get("high_score", {}).get(difficulty, 0)) for player, data in
                            players_data.items()]
        leaderboard_list.sort(key=lambda x: x[1], reverse=True)

        if not leaderboard_list or all(score == 0 for _, score in leaderboard_list):
            Label(self.lb_area, text="No scores recorded for this difficulty yet.", font=("Arial Black", 16),
                  bg=BG_COLOR, fg=TEXT_COLOR).pack()
            return

        lb_frame = Frame(self.lb_area, bg=BG_COLOR)
        lb_frame.pack(pady=10)

        header_font = ("Arial Black", 18, "bold")
        entry_font = ("Arial Black", 16)

        # Header Row
        Label(lb_frame, text="RANK | PLAYER NAME", font=header_font, bg=BG_COLOR, fg=TEXT_COLOR, anchor="w") \
            .grid(row=0, column=0, padx=10, pady=5, sticky="ew")
        Label(lb_frame, text="SCORE", font=header_font, bg=BG_COLOR, fg=TEXT_COLOR, anchor="center") \
            .grid(row=0, column=1, padx=10, pady=5, sticky="ew")

        # Entries
        for i, (player, score) in enumerate(leaderboard_list[:10], start=1):
            if score == 0:
                continue

            Label(lb_frame, text=f"{i}. {player}", font=entry_font,
                  bg=ACCENT_COLOR, fg=BG_COLOR, bd=3, relief=RAISED, width=35, anchor="w") \
                .grid(row=i, column=0, padx=5, pady=2, sticky="ew")
            Label(lb_frame, text=f"{score}", font=entry_font,
                  bg=ACCENT_COLOR, fg=BG_COLOR, bd=3, relief=RAISED, width=10, anchor="center") \
                .grid(row=i, column=1, padx=5, pady=2, sticky="ew")

        lb_frame.grid_columnconfigure(0, weight=3)
        lb_frame.grid_columnconfigure(1, weight=1)

    #  IN-GAME MENU
    def toggle_game_menu(self):
        if self.game_menu_frame and self.game_menu_frame.winfo_exists():
            self.close_game_menu()
        else:
            self.timer_started = False
            self.build_game_menu()

    def restore_game_and_menu(self):
        self.clear()
        self.show_game_screen()

        self.color_box.config(bg=COLOR_OPTIONS.get(self.current_round["correct_color"], "#000000"))

        if self.current_round and self.current_round.get("choices"):
            for c_data in self.current_round["choices"]:
                btn = Button(self.choice_frame, text=c_data["text"], font=("Arial Black", 18, "bold"),
                             fg=c_data["text_color"], bg=INPUT_BG, relief=RAISED, width=20, cursor="hand2",
                             activebackground=SUCCESS_COLOR, activeforeground=TEXT_COLOR)

                btn.config(command=lambda col=c_data["text"], b=btn: self.check_answer(col, b))
                btn.pack(side=LEFT, padx=10)

        self.timer_started = False
        self.build_game_menu()

    def build_game_menu(self):
        self.game_menu_frame = Frame(self.window, bg=BG_COLOR, bd=2, relief=RIDGE)
        self.game_menu_frame.place(relx=0.5, rely=0.5, anchor=CENTER)

        # 1. Back/Resume button
        Button(self.game_menu_frame, text="Back (Resume)", font=("Arial Black", 16, "bold"),
               bg=ACCENT_COLOR, fg=BG_COLOR, width=20, relief=RAISED, command=self.close_game_menu).pack(pady=5)

        # 2. Retry/Restart game
        Button(self.game_menu_frame, text="Retry", font=("Arial Black", 16, "bold"),
               bg=BUTTON_COLOR, fg=TEXT_COLOR, width=20, relief=RAISED, command=self.retry_game).pack(pady=5)

        # 3. Instructions
        Button(self.game_menu_frame, text="Instructions", font=("Arial Black", 16, "bold"),
               bg=MINT_COLOR, fg=TEXT_COLOR, width=20, relief=RAISED,
               command=lambda: [self.game_menu_frame.destroy(), self.show_instructions(from_game=True)]).pack(pady=5)

        # 4. Exit to Menu (Babalik sa Login/Main Menu)
        Button(self.game_menu_frame, text="Exit to Main Menu", font=("Arial Black", 16, "bold"),
               bg=ERROR_COLOR, fg=TEXT_COLOR, width=20, relief=RAISED,
               command=lambda: [self.game_menu_frame.destroy(), self.show_login_screen()]).pack(pady=5)

    def close_game_menu(self):
        if self.game_menu_frame and self.game_menu_frame.winfo_exists():
            self.game_menu_frame.destroy()
        if self.time_left > 0:
            self.timer_started = True
            self.update_timer()

    def retry_game(self):
        if self.game_menu_frame and self.game_menu_frame.winfo_exists():
            self.game_menu_frame.destroy()
        self.score = 0
        self.time_left = 60 if self.difficulty == "Easy" else 45 if self.difficulty == "Intermediate" else 30
        self.round_number = 0
        self.rounds_this_game = []
        self.first_click = False
        self.timer_started = True
        self.show_game_screen()
        self.start_game_rounds()


if __name__ == "__main__":
    ColorGame()