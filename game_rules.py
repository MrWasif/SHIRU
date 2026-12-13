ROWS = 6
COLS = 7
EMPTY = 0
PLAYER_1 = 1
PLAYER_2 = 2


def create_board():
    return [[EMPTY for _ in range(COLS)] for _ in range(ROWS)]


def is_valid_location(board, col):
    return 0 <= col < COLS and board[0][col] == EMPTY


def get_valid_moves(board):
    return [col for col in range(COLS) if is_valid_location(board, col)]


def get_next_open_row(board, col):
    for r in range(ROWS - 1, -1, -1):
        if board[r][col] == EMPTY:
            return r
    return None


def drop_piece(board, row, col, player):
    board[row][col] = player


def check_win(board, player):
    # Horizontal check
    for r in range(ROWS):
        for c in range(COLS - 3):
            if all(board[r][c + i] == player for i in range(4)):
                return True

    # Vertical check
    for c in range(COLS):
        for r in range(ROWS - 3):
            if all(board[r + i][c] == player for i in range(4)):
                return True

    # Positive diagonal check
    for r in range(ROWS - 3):
        for c in range(COLS - 3):
            if all(board[r + i][c + i] == player for i in range(4)):
                return True

    # Negative diagonal check
    for r in range(3, ROWS):
        for c in range(COLS - 3):
            if all(board[r - i][c + i] == player for i in range(4)):
                return True

    return False


def is_board_full(board):
    return len(get_valid_moves(board)) == 0


def print_board(board):
    for row in board:
        print(row)