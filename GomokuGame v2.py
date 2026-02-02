import tkinter as tk
from tkinter import ttk, messagebox
from game_logic import GomokuGame, GomokuAI
import time


BOARD_SIZE = 15
CELL_SIZE = 40
AI_DEPTH = 2
AI_ALGO_1 = "minimax"
AI_ALGO_2 = "alphabeta"

class GomokuGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Gomoku Game")
        self.root.configure(bg="#f0f0f0")

        self.game_mode = tk.StringVar(value="Human vs AI")
        self.turn_counter = [0, 0]  # Player 1, Player 2
        self.timer_seconds = [0, 0]  # Player 1, Player 2
        self.running_ai_vs_ai = False
        self.hover_circle = None
        self.active_timer = None
        self.popup_shown = False

        self.create_widgets()
        self.update_timer()

    def create_widgets(self):
        top_frame = tk.Frame(self.root, bg="#f0f0f0")
        top_frame.pack(pady=10)

        self.mode_menu = ttk.Combobox(top_frame, textvariable=self.game_mode, values=["Human vs AI", "AI vs AI"], state="readonly", width=15)
        self.mode_menu.pack(side=tk.LEFT, padx=5)

        self.start_button = tk.Button(top_frame, text="Start Game", command=self.start_game, bg="#4CAF50", fg="white", font=("Arial", 12))
        self.start_button.pack(side=tk.LEFT, padx=5)

        self.restart_button = tk.Button(top_frame, text="Restart", command=self.restart_game, bg="#2196F3", fg="white", font=("Arial", 12))
        self.restart_button.pack(side=tk.LEFT, padx=5)

        self.end_button = tk.Button(top_frame, text="End Game", command=self.end_game, bg="#f44336", fg="white", font=("Arial", 12))
        self.end_button.pack(side=tk.LEFT, padx=5)

        self.canvas = tk.Canvas(self.root, width=BOARD_SIZE*CELL_SIZE, height=BOARD_SIZE*CELL_SIZE, bg="burlywood", bd=2, relief="ridge")
        self.canvas.pack(pady=10)
        self.canvas.bind("<Button-1>", self.on_click)
        self.canvas.bind("<Motion>", self.on_hover)

        self.turn_label = tk.Label(self.root, text="Current Turn: None", font=("Arial", 12, "bold"), bg="#f0f0f0")
        self.turn_label.pack()

        stats_frame = tk.Frame(self.root, bg="#f0f0f0")
        stats_frame.pack(pady=5)

        self.p1_label = tk.Label(stats_frame, text="Player 1 - X (Black): 0 turns, 0s", font=("Arial", 11), bg="#f0f0f0", fg="black")
        self.p1_label.grid(row=0, column=0, padx=20)

        self.p2_label = tk.Label(stats_frame, text="Player 2 - O (White): 0 turns, 0s", font=("Arial", 11), bg="#f0f0f0", fg="black")
        self.p2_label.grid(row=0, column=1, padx=20)

        self.status = tk.Label(self.root, text="Welcome to Gomoku", font=("Arial", 14), bg="#f0f0f0")
        self.status.pack(pady=5)

    def draw_board(self):
        self.canvas.delete("all")
        for i in range(BOARD_SIZE):
            self.canvas.create_line(CELL_SIZE//2, CELL_SIZE//2 + i*CELL_SIZE, CELL_SIZE//2 + (BOARD_SIZE-1)*CELL_SIZE, CELL_SIZE//2 + i*CELL_SIZE)
            self.canvas.create_line(CELL_SIZE//2 + i*CELL_SIZE, CELL_SIZE//2, CELL_SIZE//2 + i*CELL_SIZE, CELL_SIZE//2 + (BOARD_SIZE-1)*CELL_SIZE)

        for row in range(BOARD_SIZE):
            for col in range(BOARD_SIZE):
                x = col * CELL_SIZE + CELL_SIZE // 2
                y = row * CELL_SIZE + CELL_SIZE // 2
                if self.game.board[row][col] == 1:
                    self.canvas.create_oval(x-12, y-12, x+12, y+12, fill="black", outline="black")
                elif self.game.board[row][col] == 2:
                    self.canvas.create_oval(x-12, y-12, x+12, y+12, fill="white", outline="black")

    def on_hover(self, event):
        self.canvas.delete("hover")
        col = event.x // CELL_SIZE
        row = event.y // CELL_SIZE
        if 0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE:
            if hasattr(self, 'game') and self.game.board[row][col] == 0:
                x = col * CELL_SIZE + CELL_SIZE // 2
                y = row * CELL_SIZE + CELL_SIZE // 2
                self.canvas.create_oval(x-12, y-12, x+12, y+12, outline="blue", width=2, tags="hover")

    def start_game(self):
        self.game = GomokuGame(board_size=BOARD_SIZE)
        if self.game_mode.get() == "Human vs AI":
            self.ai2 = GomokuAI(player=2, algorithm=AI_ALGO_1, depth=AI_DEPTH)
        else:
            self.ai1 = GomokuAI(player=1, algorithm=AI_ALGO_1, depth=AI_DEPTH)
            self.ai2 = GomokuAI(player=2, algorithm=AI_ALGO_2, depth=AI_DEPTH)

        self.popup_shown = False
        self.turn_counter = [0, 0]
        self.timer_seconds = [0, 0]
        self.running_ai_vs_ai = False
        self.draw_board()
        self.status.config(text="Game Started")
        self.turn_label.config(text="Current Turn: Player 1 (X)")

        if self.game_mode.get() == "AI vs AI":
            self.running_ai_vs_ai = True
            self.root.after(1000, self.ai_vs_ai_loop)

    def restart_game(self):
        self.running_ai_vs_ai = False
        self.root.after(100, self.start_game)

    def end_game(self):
        if messagebox.askyesno("End Game", "Are you sure you want to end the game?"):
            self.running_ai_vs_ai = False
            self.canvas.delete("all")
            self.status.config(text="Game Ended")
            self.turn_label.config(text="Current Turn: None")
            self.running_ai_vs_ai = False

    def on_click(self, event):
        if self.running_ai_vs_ai or self.game_mode.get() != "Human vs AI" or self.game.is_game_over()[0]:
            return

        if self.game.current_player != 1:
            return

        col = event.x // CELL_SIZE
        row = event.y // CELL_SIZE

        if not self.game.is_valid_move(row, col):
            self.status.config(text="Invalid move. Try again.")
            return

        self.make_move(row, col)
        self.root.after(500, self.ai_move)

    def make_move(self, row, col, ai_time=None):
        self.game.make_move(row, col)
        player = 1 if self.game.board[row][col] == 1 else 2
        self.turn_counter[player - 1] += 1

        if ai_time is not None:
            self.timer_seconds[player - 1] += round(ai_time)

        self.draw_board()
        self.check_winner()
        self.turn_label.config(text=f"Current Turn: Player {self.game.current_player} ({'X' if self.game.current_player == 1 else 'O'})")

    def ai_move(self):
        if self.game.current_player != 2 or self.game.is_game_over()[0]:
            return
        start = time.time()
        row, col = self.ai2.get_move(self.game)
        elapsed = time.time() - start
        self.make_move(row, col, ai_time=elapsed)

    def ai_vs_ai_loop(self):
        if not self.running_ai_vs_ai or self.game.is_game_over()[0]:
            self.check_winner()
            return

        current_ai = self.ai1 if self.game.current_player == 1 else self.ai2
        start = time.time()
        row, col = current_ai.get_move(self.game)
        elapsed = time.time() - start
        self.make_move(row, col, ai_time=elapsed)

        if self.running_ai_vs_ai and not self.game.is_game_over()[0]:
            self.root.after(500, self.ai_vs_ai_loop)

    def check_winner(self):
        if self.popup_shown:
            return  # ✅ Already shown, don't repeat

        over, winner = self.game.is_game_over()
        if over:
            self.running_ai_vs_ai = False  # ✅ Stop loop too
            self.popup_shown = True  # ✅ Set flag

            if winner == 1:
                self.status.config(text="Player 1 (X) wins!")
            elif winner == 2:
                self.status.config(text="Player 2 (O) wins!")
            else:
                self.status.config(text="It's a draw!")
            self.popup_endgame()

    def popup_endgame(self):
        answer = messagebox.askyesno("Game Over", "Game finished. Do you want to start a new game?")
        if answer:
            self.start_game()
        else:
            self.status.config(text="Thanks for playing!")

    def update_timer(self):
        if hasattr(self, 'game') and not self.game.is_game_over()[0]:
            current = self.game.current_player - 1
            self.timer_seconds[current] += 1
            self.p1_label.config(text=f"Player 1 - X (Black): {self.turn_counter[0]} turns, {self.timer_seconds[0]}s")
            self.p2_label.config(text=f"Player 2 - O (White): {self.turn_counter[1]} turns, {self.timer_seconds[1]}s")
        self.root.after(1000, self.update_timer)

if __name__ == '__main__':
    root = tk.Tk()
    app = GomokuGUI(root)
    root.mainloop()
