# Reflection: Refactoring Connect 4

The original code was already fairly tidy in naming, so the flake8 report was short: 32 issues, all E501 (lines over 79 characters). Most of them came from the user-interface code, where whole widgets were configured on a single line. The refactor was therefore more about structure than style.

**What changed.** I replaced magic numbers (`6`, `7`, `4`, `80`, `40`, `100000`, the scoring weights, every colour string and message) with named constants such as `ROWS`, `COLUMNS` and `WIN_LENGTH`. Game rules now live in small module-level functions (`create_board`, `is_valid_move`, `drop_piece`, `check_winner`, `is_board_full`, and so on) that take the board as a parameter and return results. The `Connect4Game` class only handles the window and whose turn it is. The two near-identical branches of `minimax` became one loop, and `main()` is guarded by `if __name__ == "__main__":`.

**What I could not follow literally.** This is a Tkinter game, not a console one, so `print_board()`, `get_player_move()` and the "X"/"O" symbols have no direct equivalent. Mouse clicks are converted by `column_from_x()` instead.

**A bug I found.** The original `draw()` called `next_open_row` with the wrong arguments, so the hover preview always raised a `TypeError`. I fixed it, which is the only intentional behaviour change.

**Verification.** I drove both versions under a virtual display with identical clicks: horizontal, vertical and diagonal wins, a 42-move draw, and Easy, Medium and Hard games against the computer. Boards, messages and popups matched every time. I also confirmed identical evaluation and minimax results on 400 random positions. The final lint result is zero issues. I did not play by hand with a real mouse.

The main lesson is that small, testable functions made the before/after comparison possible at all.
