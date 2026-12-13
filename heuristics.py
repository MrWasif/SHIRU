from game_rules import ROWS, COLS, EMPTY, check_win

PLAYER_1 = 1
PLAYER_2 = 2


def get_opponent(player):
    return PLAYER_2 if player == PLAYER_1 else PLAYER_1


def score_window(window, player, two_score, three_score, opp_three_penalty, opp_two_penalty):
    opp = get_opponent(player)
    score = 0

    player_count = window.count(player)
    opp_count = window.count(opp)
    empty_count = window.count(EMPTY)

    if player_count == 4:
        score += 100000
    elif player_count == 3 and empty_count == 1:
        score += three_score
    elif player_count == 2 and empty_count == 2:
        score += two_score

    if opp_count == 3 and empty_count == 1:
        score -= opp_three_penalty
    elif opp_count == 2 and empty_count == 2:
        score -= opp_two_penalty

    return score


def evaluate_board_with_weights(board, player, center_w, two_w, three_w, opp_three_w, opp_two_w):
    if check_win(board, player):
        return 1000000
    if check_win(board, get_opponent(player)):
        return -1000000

    score = 0

    # Center column preference
    center_col = COLS // 2
    center_array = [board[r][center_col] for r in range(ROWS)]
    score += center_array.count(player) * center_w

    # Horizontal windows
    for r in range(ROWS):
        for c in range(COLS - 3):
            window = [board[r][c + i] for i in range(4)]
            score += score_window(window, player, two_w, three_w, opp_three_w, opp_two_w)

    # Vertical windows
    for c in range(COLS):
        for r in range(ROWS - 3):
            window = [board[r + i][c] for i in range(4)]
            score += score_window(window, player, two_w, three_w, opp_three_w, opp_two_w)

    # Positive diagonal windows
    for r in range(ROWS - 3):
        for c in range(COLS - 3):
            window = [board[r + i][c + i] for i in range(4)]
            score += score_window(window, player, two_w, three_w, opp_three_w, opp_two_w)

    # Negative diagonal windows
    for r in range(3, ROWS):
        for c in range(COLS - 3):
            window = [board[r - i][c + i] for i in range(4)]
            score += score_window(window, player, two_w, three_w, opp_three_w, opp_two_w)

    return score


# Heuristic 1: Balanced Center + Line Control
def heuristic_center_control(board, player):
    return evaluate_board_with_weights(
        board, player, center_w=6, two_w=4, three_w=15, opp_three_w=18, opp_two_w=3
    )


# Heuristic 2: Aggressive Offensive Attack
def heuristic_offensive(board, player):
    return evaluate_board_with_weights(
        board, player, center_w=4, two_w=10, three_w=35, opp_three_w=10, opp_two_w=1
    )


# Heuristic 3: Defensive Threat Blocker
def heuristic_defensive(board, player):
    return evaluate_board_with_weights(
        board, player, center_w=3, two_w=3, three_w=12, opp_three_w=50, opp_two_w=12
    )


# Heuristic 4: Positional Center Dominance
def heuristic_positional(board, player):
    opp = get_opponent(player)
    base = evaluate_board_with_weights(
        board, player, center_w=14, two_w=5, three_w=14, opp_three_w=16, opp_two_w=4
    )
    # Extra reward for inner columns (2, 3, 4) vs outer edges (0, 6)
    inner_bonus = 0
    for r in range(ROWS):
        for c in [2, 3, 4]:
            if board[r][c] == player:
                inner_bonus += 2
            elif board[r][c] == opp:
                inner_bonus -= 2
    return base + inner_bonus


HEURISTICS = {
    "center_control": heuristic_center_control,
    "offensive": heuristic_offensive,
    "defensive": heuristic_defensive,
    "positional": heuristic_positional,
}