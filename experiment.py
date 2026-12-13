import random
from game_rules import (
    PLAYER_1,
    PLAYER_2,
    create_board,
    get_valid_moves,
    get_next_open_row,
    drop_piece,
    check_win,
    is_board_full,
    print_board,
)
from heuristics import HEURISTICS, get_opponent
from ai_search import choose_ai_move


def play_ai_vs_ai_game(h1_fn, h2_fn, depth=2, starting_player=PLAYER_1, randomize_tie=True):
    board = create_board()
    current_player = starting_player

    while True:
        valid_moves = get_valid_moves(board)
        if not valid_moves or is_board_full(board):
            return "DRAW"

        heuristic_fn = h1_fn if current_player == PLAYER_1 else h2_fn
        move = choose_ai_move(board, current_player, heuristic_fn, depth=depth)

        if randomize_tie and random.random() < 0.15:
            move = random.choice(valid_moves)

        row = get_next_open_row(board, move)
        if row is not None:
            drop_piece(board, row, move, current_player)

        if check_win(board, current_player):
            return current_player

        if is_board_full(board):
            return "DRAW"

        current_player = get_opponent(current_player)


def run_100_game_experiments(num_games=100, depth=2):
    print(f"=== Running {num_games} AI vs AI Games per Heuristic (depth={depth}) ===\n")
    summary = {}

    for name, h_fn in HEURISTICS.items():
        p1_wins = 0
        p2_wins = 0
        draws = 0

        for i in range(num_games):
            starter = PLAYER_1 if i % 2 == 0 else PLAYER_2
            result = play_ai_vs_ai_game(
                h_fn,
                HEURISTICS["center_control"],
                depth=depth,
                starting_player=starter,
                randomize_tie=True,
            )
            if result == PLAYER_1:
                p1_wins += 1
            elif result == PLAYER_2:
                p2_wins += 1
            else:
                draws += 1

        win_loss_ratio = p1_wins / p2_wins if p2_wins > 0 else float(p1_wins)
        summary[name] = {
            "p1_wins": p1_wins,
            "p2_wins": p2_wins,
            "draws": draws,
            "ratio": round(win_loss_ratio, 2),
        }
        print(
            f"Heuristic: {name:15s} | P1 Wins: {p1_wins:3d} | P2 Wins: {p2_wins:3d} "
            f"| Draws: {draws:2d} | W/L Ratio: {win_loss_ratio:.2f}"
        )

    print("\nExperiment completed!\n")
    return summary


def play_human_vs_ai(heuristic_name="center_control", depth=3):
    if heuristic_name not in HEURISTICS:
        heuristic_name = "center_control"

    ai_fn = HEURISTICS[heuristic_name]
    board = create_board()
    human_player = PLAYER_1
    ai_player = PLAYER_2
    current_player = human_player

    print(f"\n=== Human (Player 1) vs AI (Player 2 using '{heuristic_name}') ===")
    print("Columns are numbered 0 to 6.\n")
    print_board(board)

    while True:
        valid_moves = get_valid_moves(board)
        if not valid_moves or is_board_full(board):
            print("\nGame Over: DRAW!")
            return "DRAW"

        if current_player == human_player:
            while True:
                try:
                    col = int(input(f"Your move {valid_moves}: "))
                    if col in valid_moves:
                        break
                    print("Invalid column. Choose from:", valid_moves)
                except ValueError:
                    print("Please enter a valid integer column (0-6).")

            row = get_next_open_row(board, col)
            drop_piece(board, row, col, human_player)
        else:
            print(f"\nAI ({heuristic_name}) is thinking...")
            col = choose_ai_move(board, ai_player, ai_fn, depth=depth)
            row = get_next_open_row(board, col)
            drop_piece(board, row, col, ai_player)
            print(f"AI chose column {col}")

        print_board(board)

        if check_win(board, current_player):
            winner_label = "You (Human)" if current_player == human_player else f"AI ({heuristic_name})"
            print(f"\nGame Over: {winner_label} wins!")
            return winner_label

        if is_board_full(board):
            print("\nGame Over: DRAW!")
            return "DRAW"

        current_player = get_opponent(current_player)


if __name__ == "__main__":
    run_100_game_experiments(num_games=100, depth=2)
    play_human_vs_ai(heuristic_name="defensive", depth=3)