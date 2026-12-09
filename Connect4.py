import random
import time
import tkinter as tk
from tkinter import ttk, messagebox

ROWS, COLS = 6, 7
EMPTY, HUMAN, COMPUTER = 0, 1, 2
COLORS = {EMPTY: "#E8EEF7", HUMAN: "#FF5C68", COMPUTER: "#FFD166"}


class Connect4:
    def __init__(self, root):
        self.root = root
        self.root.title("Connect 4 • Sadə Oyun")
        self.root.configure(bg="#101827")
        self.root.resizable(False, False)
        self.board = [[EMPTY for _ in range(COLS)] for _ in range(ROWS)]
        self.turn = HUMAN
        self.game_over = False
        self.mode = tk.StringVar(value="Kompüterə qarşı")
        self.level = tk.StringVar(value="Orta")
        self.depth = tk.IntVar(value=4)
        self.debug = tk.BooleanVar(value=False)
        self.status = tk.StringVar(value="Növbə sənindir — bir sütun seç")
        self.moves = 0
        self._build_ui()
        self.new_game()

    def _build_ui(self):
        header = tk.Frame(self.root, bg="#101827")
        header.pack(fill="x", padx=22, pady=(18, 8))
        tk.Label(header, text="CONNECT 4", font=("Segoe UI", 21, "bold"), fg="#F8FAFC", bg="#101827").pack(side="left")
        tk.Label(header, text=" — dörd daşı yan-yana gətir", font=("Segoe UI", 10), fg="#94A3B8", bg="#101827").pack(side="left", padx=(8, 0), pady=(6, 0))
        controls = tk.Frame(self.root, bg="#172236")
        controls.pack(fill="x", padx=22, pady=(0, 12))
        tk.Label(controls, text="Oyun", fg="#CBD5E1", bg="#172236", font=("Segoe UI", 9)).grid(row=0, column=0, padx=(14, 6), pady=12)
        mode_box = ttk.Combobox(controls, textvariable=self.mode, values=("Kompüterə qarşı", "İki oyunçu"), state="readonly", width=17)
        mode_box.grid(row=0, column=1, padx=4, pady=12)
        mode_box.bind("<<ComboboxSelected>>", lambda _: self.new_game())
        tk.Label(controls, text="Səviyyə", fg="#CBD5E1", bg="#172236", font=("Segoe UI", 9)).grid(row=0, column=2, padx=(12, 6), pady=12)
        level_box = ttk.Combobox(controls, textvariable=self.level, values=("Asan", "Orta", "Çətin"), state="readonly", width=9)
        level_box.grid(row=0, column=3, padx=4, pady=12)
        level_box.bind("<<ComboboxSelected>>", lambda _: self.new_game())
        tk.Label(controls, text="Dərinlik", fg="#CBD5E1", bg="#172236", font=("Segoe UI", 9)).grid(row=0, column=4, padx=(12, 4), pady=12)
        tk.Spinbox(controls, from_=1, to=6, textvariable=self.depth, width=3, command=self.new_game).grid(row=0, column=5, padx=4, pady=12)
        tk.Checkbutton(controls, text="Debug", variable=self.debug, fg="#CBD5E1", bg="#172236", selectcolor="#172236", activebackground="#172236", activeforeground="#CBD5E1").grid(row=0, column=6, padx=4, pady=12)
        tk.Button(controls, text="Yeni oyun", command=self.new_game, bg="#4F46E5", fg="white", activebackground="#6366F1", activeforeground="white", relief="flat", cursor="hand2", font=("Segoe UI", 9, "bold"), padx=10, pady=6).grid(row=0, column=7, padx=(8, 14), pady=8)
        self.canvas = tk.Canvas(self.root, width=560, height=500, bg="#2563EB", highlightthickness=0, cursor="hand2")
        self.canvas.pack(padx=22, pady=(0, 10))
        self.canvas.bind("<Button-1>", self.player_click)
        self.canvas.bind("<Motion>", self.show_hover)
        self.canvas.bind("<Leave>", lambda _: self.draw())
        footer = tk.Frame(self.root, bg="#101827")
        footer.pack(fill="x", padx=22, pady=(0, 18))
        tk.Label(footer, textvariable=self.status, fg="#F8FAFC", bg="#101827", font=("Segoe UI", 10, "bold")).pack(side="left")
        tk.Label(footer, text="Qırmızı: Sən   Sarı: Kompüter", fg="#94A3B8", bg="#101827", font=("Segoe UI", 9)).pack(side="right")

    def new_game(self):
        self.board = [[EMPTY for _ in range(COLS)] for _ in range(ROWS)]
        self.turn, self.moves, self.game_over = HUMAN, 0, False
        self.status.set("Növbə sənindir — bir sütun seç")
        self.draw()

    def draw(self, hover_col=None):
        self.canvas.delete("all")
        cell = 80
        for r in range(ROWS):
            for c in range(COLS):
                x, y = c * cell + 40, r * cell + 10
                self.canvas.create_oval(x + 7, y + 7, x + cell - 7, y + cell - 7, fill=COLORS[self.board[r][c]], outline="#1D4ED8", width=3)
        if hover_col is not None and not self.game_over and self.turn == HUMAN:
            row = self.next_open_row(hover_col)
            if row is not None:
                x, y = hover_col * cell + 40, row * cell + 10
                self.canvas.create_oval(x + 7, y + 7, x + cell - 7, y + cell - 7, fill="#FF9AA2", outline="#FFFFFF", width=2, stipple="gray50")

    def show_hover(self, event):
        self.draw(max(0, min(COLS - 1, int((event.x - 40) // 80))))

    @staticmethod
    def next_open_row(col, board):
        for row in range(ROWS - 1, -1, -1):
            if board[row][col] == EMPTY:
                return row
        return None

    @staticmethod
    def drop_piece(board, col, player):
        row = Connect4.next_open_row(col, board)
        if row is not None:
            board[row][col] = player
        return row

    def player_click(self, event):
        if self.game_over or (self.mode.get() == "Kompüterə qarşı" and self.turn == COMPUTER):
            return
        col = max(0, min(COLS - 1, int((event.x - 40) // 80)))
        row = self.drop_piece(self.board, col, self.turn)
        if row is None:
            self.status.set("Bu sütun doludur — başqa sütun seç")
            return
        self.after_move(row, col, self.turn)

    def after_move(self, row, col, player):
        self.moves += 1
        self.draw()
        winner = self.check_winner_from_move(self.board, row, col, player)
        if winner:
            self.game_over = True
            name = "Sən qalib gəldin!" if winner == HUMAN else "Kompüter qalib gəldi!"
            if self.mode.get() == "İki oyunçu":
                name = f"Oyunçu {winner} qalib gəldi!"
            self.status.set(name)
            messagebox.showinfo("Oyun başa çatdı", name)
            return
        if self.moves == ROWS * COLS:
            self.game_over = True
            self.status.set("Heç-heçə — taxta doldu")
            messagebox.showinfo("Oyun başa çatdı", "Heç-heçə!")
            return
        self.turn = COMPUTER if self.turn == HUMAN else HUMAN
        if self.mode.get() == "Kompüterə qarşı" and self.turn == COMPUTER:
            self.status.set("Kompüter düşünür…")
            self.root.after(250, self.computer_move)
        else:
            self.status.set("Növbə 2-ci oyunçunundur" if self.turn == COMPUTER else "Növbə 1-ci oyunçunundur")

    def computer_move(self):
        if self.game_over:
            return
        valid = self.valid_columns(self.board)
        if not valid:
            return
        if self.level.get() == "Asan":
            col = random.choice(valid)
        elif self.level.get() == "Orta":
            col = self.medium_move(valid)
        else:
            col = self.best_move()
        row = self.drop_piece(self.board, col, COMPUTER)
        self.after_move(row, col, COMPUTER)

    def medium_move(self, valid):
        for player in (COMPUTER, HUMAN):
            for col in valid:
                test = self.copy_board(self.board)
                row = self.drop_piece(test, col, player)
                if self.check_winner_from_move(test, row, col, player):
                    return col
        center = COLS // 2
        return center if center in valid else min(valid, key=lambda c: abs(c - center))

    def best_move(self):
        depth = max(1, min(6, int(self.depth.get())))
        if self.debug.get():
            comparison = self.compare_searches(depth)
            print(f"dərinlik={depth} | pruning-siz: {comparison['plain_nodes']} düyün, {comparison['plain_time']:.4f}s | pruning-li: {comparison['pruned_nodes']} düyün, {comparison['pruned_time']:.4f}s | budanan: {comparison['cutoffs']}")
        result = self.search_root(depth, True)
        return result[0]

    def search_root(self, depth, pruning):
        best_score, best_col = -float("inf"), random.choice(self.valid_columns(self.board))
        stats = {"nodes": 0, "cutoffs": 0}
        for col in self.ordered_columns(self.board):
            child = self.copy_board(self.board)
            row = self.drop_piece(child, col, COMPUTER)
            score = self.minimax(child, depth - 1, -float("inf"), float("inf"), False, pruning, stats, (row, col, COMPUTER))
            if score > best_score:
                best_score, best_col = score, col
        return best_col, best_score, stats

    def compare_searches(self, depth):
        start = time.perf_counter()
        plain = self.search_root(depth, False)
        plain_time = time.perf_counter() - start
        start = time.perf_counter()
        pruned = self.search_root(depth, True)
        pruned_time = time.perf_counter() - start
        return {"plain_nodes": plain[2]["nodes"], "plain_time": plain_time, "pruned_nodes": pruned[2]["nodes"], "pruned_time": pruned_time, "cutoffs": pruned[2]["cutoffs"], "plain_move": plain[0], "pruned_move": pruned[0]}

    def minimax(self, board, depth, alpha, beta, maximizing, pruning=True, stats=None, last_move=None):
        if stats is not None:
            stats["nodes"] += 1
        winner = self.check_winner_from_move(board, *last_move) if last_move is not None else self.check_winner(board)
        valid = self.valid_columns(board)
        if winner == COMPUTER:
            return 100000 + depth
        if winner == HUMAN:
            return -100000 - depth
        if not valid:
            return 0
        if depth == 0:
            return self.evaluate(board)
        if maximizing:
            value = -float("inf")
            for col in self.ordered_columns(board):
                child = self.copy_board(board)
                row = self.drop_piece(child, col, COMPUTER)
                value = max(value, self.minimax(child, depth - 1, alpha, beta, False, pruning, stats, (row, col, COMPUTER)))
                if pruning:
                    alpha = max(alpha, value)
                    if alpha >= beta:
                        if stats is not None:
                            stats["cutoffs"] += 1
                        break
            return value
        value = float("inf")
        for col in self.ordered_columns(board):
            child = self.copy_board(board)
            row = self.drop_piece(child, col, HUMAN)
            value = min(value, self.minimax(child, depth - 1, alpha, beta, True, pruning, stats, (row, col, HUMAN)))
            if pruning:
                beta = min(beta, value)
                if alpha >= beta:
                    if stats is not None:
                        stats["cutoffs"] += 1
                    break
        return value

    def evaluate(self, board):
        score = 0
        center = [board[r][COLS // 2] for r in range(ROWS)]
        score += center.count(COMPUTER) * 3 - center.count(HUMAN) * 3
        for r in range(ROWS):
            for c in range(COLS - 3):
                score += self.score_window([board[r][c + i] for i in range(4)])
        for c in range(COLS):
            for r in range(ROWS - 3):
                score += self.score_window([board[r + i][c] for i in range(4)])
        for r in range(ROWS - 3):
            for c in range(COLS - 3):
                score += self.score_window([board[r + i][c + i] for i in range(4)])
        for r in range(3, ROWS):
            for c in range(COLS - 3):
                score += self.score_window([board[r - i][c + i] for i in range(4)])
        return score

    @staticmethod
    def score_window(window):
        computer, human = window.count(COMPUTER), window.count(HUMAN)
        if computer and human:
            return 0
        if computer == 4:
            return 1000
        if human == 4:
            return -1000
        if computer == 3 and window.count(EMPTY) == 1:
            return 25
        if computer == 2 and window.count(EMPTY) == 2:
            return 6
        if human == 3 and window.count(EMPTY) == 1:
            return -35
        if human == 2 and window.count(EMPTY) == 2:
            return -5
        return 0

    @staticmethod
    def count_direction(board, row, col, player, dr, dc):
        total = 0
        r, c = row + dr, col + dc
        while 0 <= r < ROWS and 0 <= c < COLS and board[r][c] == player:
            total += 1
            r, c = r + dr, c + dc
        return total

    @staticmethod
    def check_winner_from_move(board, row, col, player):
        for dr, dc in ((0, 1), (1, 0), (1, 1), (1, -1)):
            line = 1 + Connect4.count_direction(board, row, col, player, dr, dc) + Connect4.count_direction(board, row, col, player, -dr, -dc)
            if line >= 4:
                return player
        return None

    @staticmethod
    def check_winner(board):
        for r in range(ROWS):
            for c in range(COLS):
                if board[r][c] != EMPTY and Connect4.check_winner_from_move(board, r, c, board[r][c]):
                    return board[r][c]
        return None

    @staticmethod
    def valid_columns(board):
        return [c for c in range(COLS) if board[0][c] == EMPTY]

    @staticmethod
    def ordered_columns(board):
        center = COLS // 2
        return sorted(Connect4.valid_columns(board), key=lambda c: abs(c - center))

    @staticmethod
    def copy_board(board):
        return [row[:] for row in board]


if __name__ == "__main__":
    root = tk.Tk()
    try:
        ttk.Style().theme_use("clam")
    except tk.TclError:
        pass
    Connect4(root)
    root.mainloop()
