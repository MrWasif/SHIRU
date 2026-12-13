"""
CSE 4383 - Connect Four AI  (Premium Visual Board)
-------------------------------------------------
Run:  python connect_four_gui.py
Needs only the standard library (tkinter).

Features
  * Smooth gravity drop animation with a little bounce
  * Hover preview disc above the column you point at
  * Glowing, pulsing highlight on the winning four
  * Heuristic selector chips (positional / window / hybrid)
  * Scoreboard + alternating starter
  * Alpha-beta minimax AI
"""

import math
import random
import tkinter as tk
import tkinter.font as tkfont

# ----------------------------------------------------------------------------
# Game constants
# ----------------------------------------------------------------------------
ROWS, COLS = 6, 7
EMPTY, HUMAN, AI = 0, 1, 2
DEPTH = 5
COL_ORDER = [3, 2, 4, 1, 5, 0, 6]          # centre-first => better pruning

# ----------------------------------------------------------------------------
# Theme
# ----------------------------------------------------------------------------
BG        = "#0b0f1a"
PANEL     = "#131a2b"
PANEL_HI  = "#1b2540"
TEXT      = "#e8ecf8"
MUTED     = "#7d89a8"
ACCENT    = "#6c8cff"
BOARD     = "#2748c9"
BOARD_HI  = "#3b63f0"
BOARD_LO  = "#16298a"
HOLE      = "#0a1030"
HOLE_RIM  = "#0e1a5e"

# (base, dark, light)
COLORS = {
    HUMAN: ("#ef4444", "#a61b1b", "#ffb4b4"),
    AI:    ("#fbbf24", "#b4730a", "#fff0b3"),
}

# ----------------------------------------------------------------------------
# Game logic
# ----------------------------------------------------------------------------
def new_board():
    return [[EMPTY] * COLS for _ in range(ROWS)]


def valid_moves(b):
    return [c for c in COL_ORDER if b[0][c] == EMPTY]


def drop_row(b, c):
    for r in range(ROWS - 1, -1, -1):
        if b[r][c] == EMPTY:
            return r
    return None


def _build_windows():
    wins = []
    for r in range(ROWS):
        for c in range(COLS):
            for dr, dc in ((0, 1), (1, 0), (1, 1), (1, -1)):
                er, ec = r + 3 * dr, c + 3 * dc
                if 0 <= er < ROWS and 0 <= ec < COLS:
                    wins.append([(r + i * dr, c + i * dc) for i in range(4)])
    return wins


WINDOWS = _build_windows()


def winner_line(b):
    """Return (player, cells) if someone has four in a row, else None."""
    for w in WINDOWS:
        p = b[w[0][0]][w[0][1]]
        if p and all(b[r][c] == p for r, c in w):
            return p, w
    return None


# ----------------------------------------------------------------------------
# Heuristics
# ----------------------------------------------------------------------------
POS_TABLE = [
    [3, 4, 5, 7, 5, 4, 3],
    [4, 6, 8, 10, 8, 6, 4],
    [5, 8, 11, 13, 11, 8, 5],
    [5, 8, 11, 13, 11, 8, 5],
    [4, 6, 8, 10, 8, 6, 4],
    [3, 4, 5, 7, 5, 4, 3],
]


def h_positional(b):
    s = 0
    for r in range(ROWS):
        for c in range(COLS):
            if b[r][c] == AI:
                s += POS_TABLE[r][c]
            elif b[r][c] == HUMAN:
                s -= POS_TABLE[r][c]
    return s


def h_window(b):
    s = 0
    for w in WINDOWS:
        vals = [b[r][c] for r, c in w]
        a, h, e = vals.count(AI), vals.count(HUMAN), vals.count(EMPTY)
        if a and h:
            continue
        if a == 3 and e == 1:
            s += 50
        elif a == 2 and e == 2:
            s += 10
        elif a == 1 and e == 3:
            s += 1
        if h == 3 and e == 1:
            s -= 60
        elif h == 2 and e == 2:
            s -= 10
        elif h == 1 and e == 3:
            s -= 1
    return s


def h_hybrid(b):
    return h_window(b) + 2 * h_positional(b)


HEURISTICS = {
    "positional": h_positional,
    "window": h_window,
    "hybrid": h_hybrid,
}


def minimax(b, depth, alpha, beta, maximizing, heur):
    w = winner_line(b)
    if w:
        return (10 ** 6 + depth) if w[0] == AI else -(10 ** 6 + depth)
    moves = valid_moves(b)
    if not moves:
        return 0
    if depth == 0:
        return HEURISTICS[heur](b)

    if maximizing:
        best = -math.inf
        for c in moves:
            r = drop_row(b, c)
            b[r][c] = AI
            best = max(best, minimax(b, depth - 1, alpha, beta, False, heur))
            b[r][c] = EMPTY
            alpha = max(alpha, best)
            if alpha >= beta:
                break
        return best
    best = math.inf
    for c in moves:
        r = drop_row(b, c)
        b[r][c] = HUMAN
        best = min(best, minimax(b, depth - 1, alpha, beta, True, heur))
        b[r][c] = EMPTY
        beta = min(beta, best)
        if alpha >= beta:
            break
    return best


def best_move(b, heur):
    scored = []
    for c in valid_moves(b):
        r = drop_row(b, c)
        b[r][c] = AI
        v = minimax(b, DEPTH - 1, -math.inf, math.inf, False, heur)
        b[r][c] = EMPTY
        scored.append((v, c))
    top = max(v for v, _ in scored)
    return random.choice([c for v, c in scored if v == top])


# ----------------------------------------------------------------------------
# GUI
# ----------------------------------------------------------------------------
CELL = 92
PAD = 26
TOP = CELL                      # hover zone above the board
R = int(CELL * 0.40)
W = COLS * CELL + 2 * PAD
H = TOP + ROWS * CELL + PAD + 34


class ConnectFourApp:
    def __init__(self, root):
        self.root = root
        root.title("SHIRU - Connect Four AI")
        root.configure(bg=BG)
        root.resizable(False, False)

        fams = set(tkfont.families())
        base = next((f for f in ("SF Pro Display", "Segoe UI", "Helvetica Neue",
                                 "Inter", "Helvetica") if f in fams), "Helvetica")
        self.f_title = (base, 20, "bold")
        self.f_status = (base, 14, "bold")
        self.f_small = (base, 10, "bold")
        self.f_btn = (base, 12, "bold")
        self.f_col = (base, 11)

        self.heur = "positional"
        self.score = {HUMAN: 0, AI: 0, "draw": 0}
        self.starter = HUMAN
        self.hover_col = None
        self.col_labels = []
        self.busy = False
        self.game_over = False
        self.drop_id = 0
        self.pulse_job = None

        self._build_header()
        self._build_canvas()
        self.new_game(first=True)

    # ---------------------------------------------------------------- header
    def _build_header(self):
        top = tk.Frame(self.root, bg=BG)
        top.pack(fill="x", padx=PAD, pady=(18, 4))

        tk.Label(top, text="SHIRU", bg=BG, fg=COLORS[AI][0],
                 font=(self.f_title[0], 26, "bold")).pack(side="left")

        self.status = tk.Label(top, text="", font=self.f_status, bg=PANEL, fg=TEXT,
                               padx=16, pady=7)
        self.status.pack(side="right")

        bar = tk.Frame(self.root, bg=BG)
        bar.pack(fill="x", padx=PAD, pady=(8, 6))

        tk.Label(bar, text="HEURISTIC", bg=BG, fg=MUTED, font=self.f_small).pack(side="left", padx=(0, 10))
        self.chips = {}
        for name in HEURISTICS:
            lb = tk.Label(bar, text=name, font=self.f_small, padx=14, pady=7, cursor="hand2")
            lb.pack(side="left", padx=3)
            lb.bind("<Button-1>", lambda e, n=name: self.set_heuristic(n))
            lb.bind("<Enter>", lambda e, n=name: self._chip_hover(n, True))
            lb.bind("<Leave>", lambda e, n=name: self._chip_hover(n, False))
            self.chips[name] = lb
        self._refresh_chips()

        self.btn = tk.Label(bar, text="\u21bb  New Game", font=self.f_btn, bg=ACCENT, fg="white",
                            padx=18, pady=7, cursor="hand2")
        self.btn.pack(side="right")
        self.btn.bind("<Button-1>", lambda e: self.new_game())
        self.btn.bind("<Enter>", lambda e: self.btn.config(bg="#8aa3ff"))
        self.btn.bind("<Leave>", lambda e: self.btn.config(bg=ACCENT))

        sb = tk.Frame(self.root, bg=BG)
        sb.pack(fill="x", padx=PAD, pady=(2, 0))
        self.score_lbl = tk.Label(sb, text="", bg=BG, fg=MUTED, font=self.f_small)
        self.score_lbl.pack(side="left")

    def _refresh_chips(self):
        for n, lb in self.chips.items():
            if n == self.heur:
                lb.config(bg=ACCENT, fg="white")
            else:
                lb.config(bg=PANEL, fg=MUTED)

    def _chip_hover(self, name, inside):
        if name != self.heur:
            self.chips[name].config(bg=PANEL_HI if inside else PANEL,
                                    fg=TEXT if inside else MUTED)

    def set_heuristic(self, name):
        self.heur = name
        self._refresh_chips()

    def _update_score(self):
        s = self.score
        self.score_lbl.config(
            text=f"YOU {s[HUMAN]}     AI {s[AI]}     DRAWS {s['draw']}")

    def set_status(self, text, color=TEXT, bg=PANEL):
        self.status.config(text=text, fg=color, bg=bg)

    # ---------------------------------------------------------------- canvas
    def _build_canvas(self):
        self.canvas = tk.Canvas(self.root, width=W, height=H, bg=BG, highlightthickness=0)
        self.canvas.pack(padx=0, pady=(4, 10))
        self.canvas.bind("<Motion>", self._on_motion)
        self.canvas.bind("<Leave>", lambda e: self._set_hover(None))
        self.canvas.bind("<Button-1>", self._on_click)
        self._draw_board()

    def cx(self, c):
        return PAD + c * CELL + CELL / 2

    def cy(self, r):
        return TOP + r * CELL + CELL / 2

    def _round_rect(self, x1, y1, x2, y2, r, **kw):
        pts = [x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r, x2, y2 - r, x2, y2,
               x2 - r, y2, x1 + r, y2, x1, y2, x1, y2 - r, x1, y1 + r, x1, y1]
        return self.canvas.create_polygon(pts, smooth=True, **kw)

    def _draw_board(self):
        cv = self.canvas
        x1, y1 = PAD - 10, TOP - 6
        x2, y2 = PAD + COLS * CELL + 10, TOP + ROWS * CELL + 10
        # soft shadow
        for i, col in enumerate(("#070a14", "#080c18", "#0a0e1c")):
            self._round_rect(x1 - i + 2, y1 + 12 - i, x2 + i - 2, y2 + 12 + i, 34, fill=col, outline="")
        # frame, body, top-sheen
        self._round_rect(x1, y1, x2, y2, 30, fill=BOARD_LO, outline="")
        self._round_rect(x1 + 3, y1 + 3, x2 - 3, y2 - 3, 28, fill=BOARD, outline="")
        self._round_rect(x1 + 8, y1 + 7, x2 - 8, y1 + 38, 18, fill=BOARD_HI, outline="", stipple="gray25")
        # holes
        for r in range(ROWS):
            for c in range(COLS):
                x, y = self.cx(c), self.cy(r)
                cv.create_oval(x - R - 4, y - R - 4, x + R + 4, y + R + 4, fill=HOLE_RIM, outline="")
                cv.create_oval(x - R, y - R, x + R, y + R, fill=HOLE, outline="")
        # column labels
        for c in range(COLS):
            t = cv.create_text(self.cx(c), TOP + ROWS * CELL + 28, text=f"Col {c}",
                               fill=MUTED, font=self.f_col)
            self.col_labels.append(t)

    def _draw_disc(self, x, y, player, tags):
        base, dark, light = COLORS[player]
        cv = self.canvas
        ids = [
            cv.create_oval(x - R, y - R, x + R, y + R, fill=dark, outline="", tags=tags),
            cv.create_oval(x - R + 2, y - R + 2, x + R - 2, y + R - 2, fill=base, outline="", tags=tags),
            cv.create_oval(x - R * 0.68, y - R * 0.68, x + R * 0.68, y + R * 0.68,
                           fill="", outline=dark, width=2, tags=tags),
            cv.create_oval(x - R * 0.62, y - R * 0.70, x - R * 0.05, y - R * 0.22,
                           fill=light, outline="", tags=tags),
        ]
        label, size, fg = ("S", int(R * 0.85), "#ffffff") if player == HUMAN \
            else ("AI", int(R * 0.68), "#5a3500")
        ids.append(cv.create_text(x, y + 1, text=label, fill=fg,
                                  font=(self.f_title[0], size, "bold"), tags=tags))
        return ids

    # ---------------------------------------------------------------- hover
    def _col_from_x(self, x):
        c = int((x - PAD) // CELL)
        return c if 0 <= c < COLS else None

    def _on_motion(self, e):
        self._set_hover(self._col_from_x(e.x))

    def _set_hover(self, c):
        if c == self.hover_col:
            return
        self.hover_col = c
        self._draw_ghost()
        for i, t in enumerate(self.col_labels):
            self.canvas.itemconfig(t, fill=(TEXT if i == c and self._can_play() else MUTED))

    def _can_play(self):
        return (not self.busy) and (not self.game_over) and self.turn == HUMAN

    def _draw_ghost(self):
        self.canvas.delete("ghost")
        c = self.hover_col
        if c is None or not self._can_play() or self.board[0][c] != EMPTY:
            return
        x, y = self.cx(c), TOP / 2
        base = COLORS[HUMAN][0]
        self.canvas.create_oval(x - R, y - R, x + R, y + R, outline=base, width=3, tags="ghost")
        self.canvas.create_oval(x - R * 0.55, y - R * 0.55, x + R * 0.55, y + R * 0.55,
                                fill=COLORS[HUMAN][1], outline="", tags="ghost")
        self.canvas.create_polygon(x - 9, y + R + 8, x + 9, y + R + 8, x, y + R + 18,
                                   fill=base, outline="", tags="ghost")

    # ---------------------------------------------------------------- flow
    def new_game(self, first=False):
        if self.pulse_job:
            self.root.after_cancel(self.pulse_job)
            self.pulse_job = None
        self.canvas.delete("disc", "ghost", "win")
        self.board = new_board()
        self.game_over = False
        self.busy = False
        self.hover_col = None
        if not first:
            self.starter = AI if self.starter == HUMAN else HUMAN
        self.turn = self.starter
        self._update_score()
        for t in self.col_labels:
            self.canvas.itemconfig(t, fill=MUTED)
        if self.turn == HUMAN:
            self.set_status("\u25cf  Your turn", COLORS[HUMAN][0])
        else:
            self._ai_turn()

    def _on_click(self, e):
        if not self._can_play():
            return
        c = self._col_from_x(e.x)
        if c is None or self.board[0][c] != EMPTY:
            return
        self._play(c, HUMAN)

    def _play(self, c, player):
        r = drop_row(self.board, c)
        self.board[r][c] = player
        self.canvas.delete("ghost")
        self._animate_drop(r, c, player, lambda: self._after_move(player))

    def _animate_drop(self, r, c, player, done):
        self.busy = True
        self.drop_id += 1
        tag = f"drop{self.drop_id}"
        x, target = self.cx(c), self.cy(r)
        self._draw_disc(x, TOP / 2, player, ("disc", tag))
        s = {"y": TOP / 2, "v": 0.0, "bounce": 0}

        def step():
            s["v"] += 2.0
            ny = s["y"] + s["v"]
            if ny >= target:
                self.canvas.move(tag, 0, target - s["y"])
                s["y"] = target
                if s["bounce"] < 2 and abs(s["v"]) > 9:
                    s["v"] = -s["v"] * 0.28
                    s["bounce"] += 1
                else:
                    done()
                    return
            else:
                self.canvas.move(tag, 0, ny - s["y"])
                s["y"] = ny
            self.root.after(14, step)

        step()

    def _after_move(self, player):
        self.busy = False
        w = winner_line(self.board)
        if w:
            self._finish(w)
            return
        if not valid_moves(self.board):
            self.game_over = True
            self.score["draw"] += 1
            self._update_score()
            self.set_status("\u25cf  It's a draw", MUTED)
            return
        self.turn = AI if player == HUMAN else HUMAN
        if self.turn == AI:
            self._ai_turn()
        else:
            self.set_status("\u25cf  Your turn", COLORS[HUMAN][0])
            self._draw_ghost()

    def _ai_turn(self):
        self.busy = True
        self.set_status(f"\u25cf  AI ({self.heur}) thinking\u2026", COLORS[AI][0])
        self.root.after(350, self._ai_move)

    def _ai_move(self):
        c = best_move(self.board, self.heur)
        self._play(c, AI)

    def _finish(self, w):
        player, cells = w
        self.game_over = True
        self.score[player] += 1
        self._update_score()
        if player == HUMAN:
            self.set_status("\U0001F389  You win!", COLORS[HUMAN][0])
        else:
            self.set_status(f"\U0001F916  AI ({self.heur}) Wins!", COLORS[AI][0])
        self._highlight(cells)

    def _highlight(self, cells):
        cv = self.canvas
        pts = []
        for r, c in cells:
            x, y = self.cx(c), self.cy(r)
            pts += [x, y]
            cv.create_oval(x - R - 5, y - R - 5, x + R + 5, y + R + 5,
                           outline="#ffffff", width=4, tags=("win", "ring"))
        cv.create_line(*pts, fill="#ffffff", width=5, capstyle="round", tags="win")
        s = {"t": 0}

        def pulse():
            s["t"] += 1
            wv = 2 + 3 * (1 + math.sin(s["t"] * 0.25)) / 2
            cv.itemconfig("ring", width=wv)
            self.pulse_job = self.root.after(30, pulse)

        pulse()


def main():
    root = tk.Tk()
    ConnectFourApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()