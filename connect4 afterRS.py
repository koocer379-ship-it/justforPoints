"""A graphical Connect 4 game with a configurable computer opponent."""

import random
import time
import tkinter as tk
from tkinter import messagebox, ttk


ROWS = 6
COLUMNS = 7
WIN_LENGTH = 4
EMPTY = 0
HUMAN = 1
COMPUTER = 2
MIN_DEPTH = 1
MAX_DEPTH = 6
CENTER_COLUMN = COLUMNS // 2
BOARD_CELL_SIZE = 80
BOARD_X_OFFSET = 40
BOARD_Y_OFFSET = 10
BOARD_WIDTH = 560
BOARD_HEIGHT = 500
FULL_BOARD_SCORE = 100000
WINDOW_SCORE = 1000
COLORS = {EMPTY: "#E8EEF7", HUMAN: "#FF5C68", COMPUTER: "#FFD166"}
DIRECTIONS = ((0, 1), (1, 0), (1, 1), (1, -1))


class Connect4:
    """Manage the Connect 4 interface, game state, and computer player."""

    def __init__(self, root):
        """Create a new game and build its graphical interface."""
        self.root = root
        self.root.title("Connect 4 • Sadə Oyun")
        self.root.configure(bg="#101827")
        self.root.resizable(False, False)
        self.board = self.create_board()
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

    @staticmethod
    def create_board():
        """Return an empty board with the standard game dimensions."""
        return [[EMPTY for _ in range(COLUMNS)] for _ in range(ROWS)]

    def _build_ui(self):
        """Create the controls, board canvas, and status labels."""
        header = tk.Frame(self.root, bg="#101827")
        header.pack(fill="x", padx=22, pady=(18, 8))
        tk.Label(
            header,
            text="CONNECT 4",
            font=("Segoe UI", 21, "bold"),
            fg="#F8FAFC",
            bg="#101827",
        ).pack(side="left")
        tk.Label(
            header,
            text=" — dörd daşı yan-yana gətir",
            font=("Segoe UI", 10),
            fg="#94A3B8",
            bg="#101827",
        ).pack(side="left", padx=(8, 0), pady=(6, 0))

        controls = tk.Frame(self.root, bg="#172236")
        controls.pack(fill="x", padx=22, pady=(0, 12))
        self._build_controls(controls)

        self.canvas = tk.Canvas(
            self.root,
            width=BOARD_WIDTH,
            height=BOARD_HEIGHT,
            bg="#2563EB",
            highlightthickness=0,
            cursor="hand2",
        )
        self.canvas.pack(padx=22, pady=(0, 10))
        self.canvas.bind("<Button-1>", self.player_click)
        self.canvas.bind("<Motion>", self.show_hover)
        self.canvas.bind("<Leave>", lambda _: self.draw())

        footer = tk.Frame(self.root, bg="#101827")
        footer.pack(fill="x", padx=22, pady=(0, 18))
        tk.Label(
            footer,
            textvariable=self.status,
            fg="#F8FAFC",
            bg="#101827",
            font=("Segoe UI", 10, "bold"),
        ).pack(side="left")
        tk.Label(
            footer,
            text="Qırmızı: Sən   Sarı: Kompüter",
            fg="#94A3B8",
            bg="#101827",
            font=("Segoe UI", 9),
        ).pack(side="right")

    def _build_controls(self, controls):
        """Add the game mode, level, depth, debug, and reset controls."""
        label_style = {
            "fg": "#CBD5E1",
            "bg": "#172236",
            "font": ("Segoe UI", 9),
        }
        tk.Label(controls, text="Oyun", **label_style).grid(
            row=0, column=0, padx=(14, 6), pady=12
        )
        mode_box = ttk.Combobox(
            controls,
            textvariable=self.mode,
            values=("Kompüterə qarşı", "İki oyunçu"),
            state="readonly",
            width=17,
        )
        mode_box.grid(row=0, column=1, padx=4, pady=12)
        mode_box.bind("<<ComboboxSelected>>", lambda _: self.new_game())

        tk.Label(controls, text="Səviyyə", **label_style).grid(
            row=0, column=2, padx=(12, 6), pady=12
        )
        level_box = ttk.Combobox(
            controls,
            textvariable=self.level,
            values=("Asan", "Orta", "Çətin"),
            state="readonly",
            width=9,
        )
        level_box.grid(row=0, column=3, padx=4, pady=12)
        level_box.bind("<<ComboboxSelected>>", lambda _: self.new_game())

        tk.Label(controls, text="Dərinlik", **label_style).grid(
            row=0, column=4, padx=(12, 4), pady=12
        )
        tk.Spinbox(
            controls,
            from_=MIN_DEPTH,
            to=MAX_DEPTH,
            textvariable=self.depth,
            width=3,
            command=self.new_game,
        ).grid(row=0, column=5, padx=4, pady=12)
        tk.Checkbutton(
            controls,
            text="Debug",
            variable=self.debug,
            fg="#CBD5E1",
            bg="#172236",
            selectcolor="#172236",
            activebackground="#172236",
            activeforeground="#CBD5E1",
        ).grid(row=0, column=6, padx=4, pady=12)
        tk.Button(
            controls,
            text="Yeni oyun",
            command=self.new_game,
            bg="#4F46E5",
            fg="white",
            activebackground="#6366F1",
            activeforeground="white",
            relief="flat",
            cursor="hand2",
            font=("Segoe UI", 9, "bold"),
            padx=10,
            pady=6,
        ).grid(row=0, column=7, padx=(8, 14), pady=8)

    def new_game(self):
        """Reset the board, turn counter, status, and game-over state."""
        self.board = self.create_board()
        self.turn, self.moves, self.game_over = HUMAN, 0, False
        self.status.set("Növbə sənindir — bir sütun seç")
        self.draw()

    def draw(self, hover_column=None):
        """Redraw the board and an optional translucent hover piece."""
        self.canvas.delete("all")
        for row in range(ROWS):
            for column in range(COLUMNS):
                x, y = self._cell_position(row, column)
                self.canvas.create_oval(
                    x + 7,
                    y + 7,
                    x + BOARD_CELL_SIZE - 7,
                    y + BOARD_CELL_SIZE - 7,
                    fill=COLORS[self.board[row][column]],
                    outline="#1D4ED8",
                    width=3,
                )
        if (
            hover_column is not None
            and not self.game_over
            and self.turn == HUMAN
        ):
            row = self.next_open_row(hover_column, self.board)
            if row is not None:
                x, y = self._cell_position(row, hover_column)
                self.canvas.create_oval(
                    x + 7,
                    y + 7,
                    x + BOARD_CELL_SIZE - 7,
                    y + BOARD_CELL_SIZE - 7,
                    fill="#FF9AA2",
                    outline="#FFFFFF",
                    width=2,
                    stipple="gray50",
                )

    @staticmethod
    def _cell_position(row, column):
        """Return the canvas coordinates for a board cell."""
        return (
            column * BOARD_CELL_SIZE + BOARD_X_OFFSET,
            row * BOARD_CELL_SIZE + BOARD_Y_OFFSET,
        )

    def show_hover(self, event):
        """Display the piece preview for the column under the pointer."""
        column = self.column_from_x(event.x)
        self.draw(column)

    @staticmethod
    def column_from_x(x_position):
        """Convert a canvas x-coordinate into a valid board column."""
        raw_column = int((x_position - BOARD_X_OFFSET) // BOARD_CELL_SIZE)
        return max(0, min(COLUMNS - 1, raw_column))

    @staticmethod
    def next_open_row(column, board):
        """Return the lowest empty row in a column, or None if it is full."""
        for row in range(ROWS - 1, -1, -1):
            if board[row][column] == EMPTY:
                return row
        return None

    @classmethod
    def drop_piece(cls, board, column, player):
        """Drop a player's piece into a column and return its row."""
        row = cls.next_open_row(column, board)
        if row is not None:
            board[row][column] = player
        return row

    def player_click(self, event):
        """Handle a human click by attempting to play in its column."""
        if self.game_over or (
            self.mode.get() == "Kompüterə qarşı" and self.turn == COMPUTER
        ):
            return
        column = self.column_from_x(event.x)
        row = self.drop_piece(self.board, column, self.turn)
        if row is None:
            self.status.set("Bu sütun doludur — başqa sütun seç")
            return
        self.after_move(row, column, self.turn)

    def after_move(self, row, column, player):
        """Update the interface and schedule the next turn after a move."""
        self.moves += 1
        self.draw()
        winner = self.check_winner_from_move(self.board, row, column, player)
        if winner:
            self._finish_with_winner(winner)
            return
        if self.moves == ROWS * COLUMNS:
            self.game_over = True
            self.status.set("Heç-heçə — taxta doldu")
            messagebox.showinfo("Oyun başa çatdı", "Heç-heçə!")
            return
        self.turn = COMPUTER if self.turn == HUMAN else HUMAN
        if self.mode.get() == "Kompüterə qarşı" and self.turn == COMPUTER:
            self.status.set("Kompüter düşünür…")
            self.root.after(250, self.computer_move)
        else:
            status = (
                "Növbə 2-ci oyunçunundur"
                if self.turn == COMPUTER
                else "Növbə 1-ci oyunçunundur"
            )
            self.status.set(status)

    def _finish_with_winner(self, winner):
        """Set the winner status and show the end-of-game message."""
        self.game_over = True
        name = (
            "Sən qalib gəldin!"
            if winner == HUMAN
            else "Kompüter qalib gəldi!"
        )
        if self.mode.get() == "İki oyunçu":
            name = f"Oyunçu {winner} qalib gəldi!"
        self.status.set(name)
        messagebox.showinfo("Oyun başa çatdı", name)

    def computer_move(self):
        """Choose and play a computer move according to the selected level."""
        if self.game_over:
            return
        valid = self.valid_columns(self.board)
        if not valid:
            return
        if self.level.get() == "Asan":
            column = random.choice(valid)
        elif self.level.get() == "Orta":
            column = self.medium_move(valid)
        else:
            column = self.best_move()
        row = self.drop_piece(self.board, column, COMPUTER)
        self.after_move(row, column, COMPUTER)

    def medium_move(self, valid):
        """Choose a winning move, a blocking move, or a center-biased move."""
        for player in (COMPUTER, HUMAN):
            for column in valid:
                test_board = self.copy_board(self.board)
                row = self.drop_piece(test_board, column, player)
                if self.check_winner_from_move(
                    test_board, row, column, player
                ):
                    return column
        return (
            CENTER_COLUMN
            if CENTER_COLUMN in valid
            else min(valid, key=lambda item: abs(item - CENTER_COLUMN))
        )

    def best_move(self):
        """Return the strongest move found by the minimax search."""
        depth = max(MIN_DEPTH, min(MAX_DEPTH, int(self.depth.get())))
        if self.debug.get():
            comparison = self.compare_searches(depth)
            print(
                f"dərinlik={depth} | pruning-siz: "
                f"{comparison['plain_nodes']} düyün, "
                f"{comparison['plain_time']:.4f}s | pruning-li: "
                f"{comparison['pruned_nodes']} düyün, "
                f"{comparison['pruned_time']:.4f}s | budanan: "
                f"{comparison['cutoffs']}"
            )
        result = self.search_root(depth, True)
        return result[0]

    def search_root(self, depth, pruning):
        """Evaluate all root moves and return the best move and statistics."""
        valid = self.valid_columns(self.board)
        best_score = -float("inf")
        best_column = random.choice(valid)
        stats = {"nodes": 0, "cutoffs": 0}
        for column in self.ordered_columns(self.board):
            child = self.copy_board(self.board)
            row = self.drop_piece(child, column, COMPUTER)
            score = self.minimax(
                child,
                depth - 1,
                -float("inf"),
                float("inf"),
                False,
                pruning,
                stats,
                (row, column, COMPUTER),
            )
            if score > best_score:
                best_score, best_column = score, column
        return best_column, best_score, stats

    def compare_searches(self, depth):
        """Compare minimax node counts with and without alpha-beta pruning."""
        start = time.perf_counter()
        plain = self.search_root(depth, False)
        plain_time = time.perf_counter() - start
        start = time.perf_counter()
        pruned = self.search_root(depth, True)
        pruned_time = time.perf_counter() - start
        return {
            "plain_nodes": plain[2]["nodes"],
            "plain_time": plain_time,
            "pruned_nodes": pruned[2]["nodes"],
            "pruned_time": pruned_time,
            "cutoffs": pruned[2]["cutoffs"],
            "plain_move": plain[0],
            "pruned_move": pruned[0],
        }

    def minimax(
        self,
        board,
        depth,
        alpha,
        beta,
        maximizing,
        pruning=True,
        stats=None,
        last_move=None,
    ):
        """Score a position recursively with optional alpha-beta pruning."""
        if stats is not None:
            stats["nodes"] += 1
        winner = (
            self.check_winner_from_move(board, *last_move)
            if last_move is not None
            else self.check_winner(board)
        )
        valid = self.valid_columns(board)
        if winner == COMPUTER:
            return FULL_BOARD_SCORE + depth
        if winner == HUMAN:
            return -FULL_BOARD_SCORE - depth
        if not valid:
            return 0
        if depth == 0:
            return self.evaluate(board)
        if maximizing:
            return self._max_value(
                board, depth, alpha, beta, pruning, stats
            )
        return self._min_value(board, depth, alpha, beta, pruning, stats)

    def _max_value(self, board, depth, alpha, beta, pruning, stats):
        """Find the maximum child value for the computer player."""
        value = -float("inf")
        for column in self.ordered_columns(board):
            child = self.copy_board(board)
            row = self.drop_piece(child, column, COMPUTER)
            value = max(
                value,
                self.minimax(
                    child,
                    depth - 1,
                    alpha,
                    beta,
                    False,
                    pruning,
                    stats,
                    (row, column, COMPUTER),
                ),
            )
            if pruning:
                alpha = max(alpha, value)
                if alpha >= beta:
                    if stats is not None:
                        stats["cutoffs"] += 1
                    break
        return value

    def _min_value(self, board, depth, alpha, beta, pruning, stats):
        """Find the minimum child value for the human player."""
        value = float("inf")
        for column in self.ordered_columns(board):
            child = self.copy_board(board)
            row = self.drop_piece(child, column, HUMAN)
            value = min(
                value,
                self.minimax(
                    child,
                    depth - 1,
                    alpha,
                    beta,
                    True,
                    pruning,
                    stats,
                    (row, column, HUMAN),
                ),
            )
            if pruning:
                beta = min(beta, value)
                if alpha >= beta:
                    if stats is not None:
                        stats["cutoffs"] += 1
                    break
        return value

    def evaluate(self, board):
        """Return a heuristic score for a non-terminal board position."""
        score = 0
        center = [board[row][CENTER_COLUMN] for row in range(ROWS)]
        score += center.count(COMPUTER) * 3 - center.count(HUMAN) * 3
        for row in range(ROWS):
            for column in range(COLUMNS - WIN_LENGTH + 1):
                score += self.score_window(
                    [
                        board[row][column + offset]
                        for offset in range(WIN_LENGTH)
                    ]
                )
        for column in range(COLUMNS):
            for row in range(ROWS - WIN_LENGTH + 1):
                score += self.score_window(
                    [
                        board[row + offset][column]
                        for offset in range(WIN_LENGTH)
                    ]
                )
        for row in range(ROWS - WIN_LENGTH + 1):
            for column in range(COLUMNS - WIN_LENGTH + 1):
                score += self.score_window(
                    [
                        board[row + offset][column + offset]
                        for offset in range(WIN_LENGTH)
                    ]
                )
        for row in range(WIN_LENGTH - 1, ROWS):
            for column in range(COLUMNS - WIN_LENGTH + 1):
                score += self.score_window(
                    [
                        board[row - offset][column + offset]
                        for offset in range(WIN_LENGTH)
                    ]
                )
        return score

    @staticmethod
    def score_window(window):
        """Return the heuristic value of a four-cell window."""
        computer = window.count(COMPUTER)
        human = window.count(HUMAN)
        if computer and human:
            return 0
        if computer == WIN_LENGTH:
            return WINDOW_SCORE
        if human == WIN_LENGTH:
            return -WINDOW_SCORE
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
    def count_direction(board, row, column, player, row_step, column_step):
        """Count consecutive pieces from a position in one direction."""
        total = 0
        current_row = row + row_step
        current_column = column + column_step
        while (
            0 <= current_row < ROWS
            and 0 <= current_column < COLUMNS
            and board[current_row][current_column] == player
        ):
            total += 1
            current_row += row_step
            current_column += column_step
        return total

    @classmethod
    def check_winner_from_move(cls, board, row, column, player):
        """Return a player when the latest move creates a winning line."""
        for row_step, column_step in DIRECTIONS:
            line = 1 + cls.count_direction(
                board, row, column, player, row_step, column_step
            )
            line += cls.count_direction(
                board, row, column, player, -row_step, -column_step
            )
            if line >= WIN_LENGTH:
                return player
        return None

    @classmethod
    def check_winner(cls, board):
        """Return the first player with a winning line, or None."""
        for row in range(ROWS):
            for column in range(COLUMNS):
                player = board[row][column]
                if player != EMPTY and cls.check_winner_from_move(
                    board, row, column, player
                ):
                    return player
        return None

    @staticmethod
    def valid_columns(board):
        """Return columns whose top cell is empty."""
        return [
            column for column in range(COLUMNS) if board[0][column] == EMPTY
        ]

    @classmethod
    def ordered_columns(cls, board):
        """Return valid columns ordered from the center outward."""
        return sorted(
            cls.valid_columns(board),
            key=lambda column: abs(column - CENTER_COLUMN),
        )

    @staticmethod
    def copy_board(board):
        """Return a shallow row-by-row copy of a board."""
        return [row[:] for row in board]


def main():
    """Create the application window and start the Tkinter event loop."""
    root = tk.Tk()
    try:
        ttk.Style().theme_use("clam")
    except tk.TclError:
        pass
    Connect4(root)
    root.mainloop()


if __name__ == "__main__":
    main()
