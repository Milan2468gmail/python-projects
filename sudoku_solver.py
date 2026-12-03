"""Sudoku Solver using Backtracking.

Run:  python sudoku_solver.py
Enter 9 rows of 9 digits (use 0 or . for empty cells), or press Enter to use the sample puzzle.
"""
import time

SAMPLE = [
    "530070000",
    "600195000",
    "098000060",
    "800060003",
    "400803001",
    "700020006",
    "060000280",
    "000419005",
    "000080079",
]


def parse_board(rows):
    """Convert 9 strings into a 9x9 list of ints. '.' counts as 0."""
    if len(rows) != 9 or any(len(r) != 9 for r in rows):
        raise ValueError("Board must be 9 rows of 9 characters.")
    return [[0 if ch == "." else int(ch) for ch in row] for row in rows]


def is_valid(board, row, col, num):
    """Check that num can be placed at (row, col)."""
    if num in board[row]:
        return False
    if any(board[r][col] == num for r in range(9)):
        return False
    br, bc = 3 * (row // 3), 3 * (col // 3)
    for r in range(br, br + 3):
        for c in range(bc, bc + 3):
            if board[r][c] == num:
                return False
    return True


def board_is_consistent(board):
    """Check the starting puzzle has no duplicate digits."""
    for r in range(9):
        for c in range(9):
            num = board[r][c]
            if num:
                board[r][c] = 0
                ok = is_valid(board, r, c, num)
                board[r][c] = num
                if not ok:
                    return False
    return True


def find_empty(board):
    for r in range(9):
        for c in range(9):
            if board[r][c] == 0:
                return r, c
    return None


def solve(board):
    """Solve in place with backtracking. Returns True if solved."""
    spot = find_empty(board)
    if spot is None:
        return True
    row, col = spot
    for num in range(1, 10):
        if is_valid(board, row, col, num):
            board[row][col] = num          # choose
            if solve(board):               # explore
                return True
            board[row][col] = 0            # undo (backtrack)
    return False


def print_board(board):
    for r in range(9):
        if r % 3 == 0 and r != 0:
            print("------+-------+------")
        line = ""
        for c in range(9):
            if c % 3 == 0 and c != 0:
                line += "| "
            line += (str(board[r][c]) if board[r][c] else ".") + " "
        print(line)


def main():
    print("Enter 9 rows (digits, 0 or . for blanks). Press Enter on the first row to use the sample.")
    first = input("Row 1: ").strip()
    if first == "":
        rows = SAMPLE
    else:
        rows = [first] + [input(f"Row {i}: ").strip() for i in range(2, 10)]

    try:
        board = parse_board(rows)
    except ValueError as e:
        print("Invalid input:", e)
        return

    if not board_is_consistent(board):
        print("This puzzle breaks Sudoku rules (duplicate digit in a row, column or box).")
        return

    print("\nPuzzle:")
    print_board(board)

    start = time.perf_counter()
    solved = solve(board)
    elapsed = time.perf_counter() - start

    if solved:
        print(f"\nSolved in {elapsed:.4f} seconds:")
        print_board(board)
    else:
        print("\nNo solution exists for this puzzle.")


if __name__ == "__main__":
    main()
