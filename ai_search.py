import math
from game_rules import (
    get_valid_moves,
    get_next_open_row,
    drop_piece,
    check_win,
    is_board_full,
)

PLAYER_1 = 1
PLAYER_2 = 2


def get_opponent(player):
    return PLAYER_2 if player == PLAYER_1 else PLAYER_1


def copy_board(board):
    return [row[:] for row in board]


def is_terminal_node(board):
    return check_win(board, PLAYER_1) or check_win(board, PLAYER_2) or is_board_full(board)


def minimax_alpha_beta(board, depth, alpha, beta, is_maximizing, root_player, heuristic_fn):
    opp_player = get_opponent(root_player)
    valid_moves = get_valid_moves(board)
    terminal = is_terminal_node(board)

    if depth == 0 or terminal:
        if terminal:
            if check_win(board, root_player):
                return None, 1000000 + depth * 1000
            elif check_win(board, opp_player):
                return None, -1000000 - depth * 1000
            else:
                return None, 0
        else:
            return None, heuristic_fn(board, root_player)

    # Prefer center columns slightly earlier for better pruning
    ordered_moves = sorted(valid_moves, key=lambda c: abs(3 - c))

    if is_maximizing:
        value = -math.inf
        best_move = ordered_moves[0]
        for col in ordered_moves:
            row = get_next_open_row(board, col)
            temp_board = copy_board(board)
            drop_piece(temp_board, row, col, root_player)
            _, new_score = minimax_alpha_beta(
                temp_board, depth - 1, alpha, beta, False, root_player, heuristic_fn
            )
            if new_score > value:
                value = new_score
                best_move = col
            alpha = max(alpha, value)
            if alpha >= beta:
                break
        return best_move, value

    else:
        value = math.inf
        best_move = ordered_moves[0]
        for col in ordered_moves:
            row = get_next_open_row(board, col)
            temp_board = copy_board(board)
            drop_piece(temp_board, row, col, opp_player)
            _, new_score = minimax_alpha_beta(
                temp_board, depth - 1, alpha, beta, True, root_player, heuristic_fn
            )
            if new_score < value:
                value = new_score
                best_move = col
            beta = min(beta, value)
            if alpha >= beta:
                break
        return best_move, value


def choose_ai_move(board, player, heuristic_fn, depth=3):
    move, _ = minimax_alpha_beta(
        board, depth, -math.inf, math.inf, True, player, heuristic_fn
    )
    return move