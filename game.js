const ROWS = 6;
const COLS = 7;
const EMPTY = 0;
const HUMAN = 1;
const AI = 2;
const DEPTH = 4;
const COL_ORDER = [3, 2, 4, 1, 5, 0, 6];

const COLORS_CFG = {
  [HUMAN]: { base: "#ef4444", dark: "#a61b1b", light: "#ffb4b4", text: "#ffffff", label: "S" },
  [AI]: { base: "#fbbf24", dark: "#b4730a", light: "#fff0b3", text: "#5a3500", label: "AI" },
};

const POS_TABLE = [
  [3, 4, 5, 7, 5, 4, 3],
  [4, 6, 8, 10, 8, 6, 4],
  [5, 8, 11, 13, 11, 8, 5],
  [5, 8, 11, 13, 11, 8, 5],
  [4, 6, 8, 10, 8, 6, 4],
  [3, 4, 5, 7, 5, 4, 3],
];

const CELL = 92;
const PAD = 26;
const TOP = CELL;
const R = Math.floor(CELL * 0.4);

const canvas = document.getElementById("gameCanvas");
const ctx = canvas.getContext("2d");
const statusBadge = document.getElementById("statusBadge");
const scoreBar = document.getElementById("scoreBar");
const newGameBtn = document.getElementById("newGameBtn");
const chips = document.querySelectorAll(".chip");

let board = [];
let currentHeuristic = "positional";
let score = { [HUMAN]: 0, [AI]: 0, draw: 0 };
let starter = HUMAN;
let turn = HUMAN;
let hoverCol = null;
let busy = false;
let gameOver = false;
let winLine = null;
let animDisc = null;
let pulseTick = 0;

function buildWindows() {
  const wins = [];
  for (let r = 0; r < ROWS; r++) {
    for (let c = 0; c < COLS; c++) {
      for (const [dr, dc] of [[0, 1], [1, 0], [1, 1], [1, -1]]) {
        const er = r + 3 * dr;
        const ec = c + 3 * dc;
        if (er >= 0 && er < ROWS && ec >= 0 && ec < COLS) {
          wins.push([0, 1, 2, 3].map((i) => [r + i * dr, c + i * dc]));
        }
      }
    }
  }
  return wins;
}

const WINDOWS = buildWindows();

function createBoard() {
  return Array.from({ length: ROWS }, () => Array(COLS).fill(EMPTY));
}

function validMoves(b) {
  return COL_ORDER.filter((c) => b[0][c] === EMPTY);
}

function dropRow(b, c) {
  for (let r = ROWS - 1; r >= 0; r--) {
    if (b[r][c] === EMPTY) return r;
  }
  return null;
}

function findWinner(b) {
  for (const w of WINDOWS) {
    const [r0, c0] = w[0];
    const p = b[r0][c0];
    if (p !== EMPTY && w.every(([r, c]) => b[r][c] === p)) {
      return { player: p, cells: w };
    }
  }
  return null;
}

function hPositional(b) {
  let s = 0;
  for (let r = 0; r < ROWS; r++) {
    for (let c = 0; c < COLS; c++) {
      if (b[r][c] === AI) s += POS_TABLE[r][c];
      else if (b[r][c] === HUMAN) s -= POS_TABLE[r][c];
    }
  }
  return s;
}

function hWindow(b) {
  let s = 0;
  for (const w of WINDOWS) {
    const vals = w.map(([r, c]) => b[r][c]);
    const a = vals.filter((v) => v === AI).length;
    const h = vals.filter((v) => v === HUMAN).length;
    const e = vals.filter((v) => v === EMPTY).length;
    if (a > 0 && h > 0) continue;
    if (a === 3 && e === 1) s += 50;
    else if (a === 2 && e === 2) s += 10;
    else if (a === 1 && e === 3) s += 1;

    if (h === 3 && e === 1) s -= 60;
    else if (h === 2 && e === 2) s -= 10;
    else if (h === 1 && e === 3) s -= 1;
  }
  return s;
}

function hHybrid(b) {
  return hWindow(b) + 2 * hPositional(b);
}

function evaluate(b, heur) {
  if (heur === "window") return hWindow(b);
  if (heur === "hybrid") return hHybrid(b);
  return hPositional(b);
}

function minimax(b, depth, alpha, beta, maximizing, heur) {
  const win = findWinner(b);
  if (win) {
    return win.player === AI ? 1000000 + depth : -(1000000 + depth);
  }
  const moves = validMoves(b);
  if (moves.length === 0) return 0;
  if (depth === 0) return evaluate(b, heur);

  if (maximizing) {
    let best = -Infinity;
    for (const c of moves) {
      const r = dropRow(b, c);
      b[r][c] = AI;
      best = Math.max(best, minimax(b, depth - 1, alpha, beta, false, heur));
      b[r][c] = EMPTY;
      alpha = Math.max(alpha, best);
      if (alpha >= beta) break;
    }
    return best;
  } else {
    let best = Infinity;
    for (const c of moves) {
      const r = dropRow(b, c);
      b[r][c] = HUMAN;
      best = Math.min(best, minimax(b, depth - 1, alpha, beta, true, heur));
      b[r][c] = EMPTY;
      beta = Math.min(beta, best);
      if (alpha >= beta) break;
    }
    return best;
  }
}

function bestMove(b, heur) {
  const scored = [];
  for (const c of validMoves(b)) {
    const r = dropRow(b, c);
    b[r][c] = AI;
    const val = minimax(b, DEPTH - 1, -Infinity, Infinity, false, heur);
    b[r][c] = EMPTY;
    scored.push({ val, col: c });
  }
  const maxVal = Math.max(...scored.map((item) => item.val));
  const topCols = scored.filter((item) => item.val === maxVal).map((item) => item.col);
  return topCols[Math.floor(Math.random() * topCols.length)];
}

function cx(c) {
  return PAD + c * CELL + CELL / 2;
}

function cy(r) {
  return TOP + r * CELL + CELL / 2;
}

function roundRectPath(x, y, w, h, rad) {
  ctx.beginPath();
  ctx.moveTo(x + rad, y);
  ctx.lineTo(x + w - rad, y);
  ctx.quadraticCurveTo(x + w, y, x + w, y + rad);
  ctx.lineTo(x + w, y + h - rad);
  ctx.quadraticCurveTo(x + w, y + h, x + w - rad, y + h);
  ctx.lineTo(x + rad, y + h);
  ctx.quadraticCurveTo(x, y + h, x, y + h - rad);
  ctx.lineTo(x, y + rad);
  ctx.quadraticCurveTo(x, y, x + rad, y);
  ctx.closePath();
}

function drawDisc(x, y, player) {
  const cfg = COLORS_CFG[player];
  ctx.save();

  ctx.beginPath();
  ctx.arc(x, y, R, 0, Math.PI * 2);
  ctx.fillStyle = cfg.dark;
  ctx.fill();

  ctx.beginPath();
  ctx.arc(x, y, R - 2, 0, Math.PI * 2);
  ctx.fillStyle = cfg.base;
  ctx.fill();

  ctx.beginPath();
  ctx.arc(x, y, R * 0.68, 0, Math.PI * 2);
  ctx.strokeStyle = cfg.dark;
  ctx.lineWidth = 2;
  ctx.stroke();

  ctx.beginPath();
  ctx.ellipse(x - R * 0.33, y - R * 0.46, R * 0.28, R * 0.18, -0.5, 0, Math.PI * 2);
  ctx.fillStyle = cfg.light;
  ctx.fill();

  ctx.fillStyle = cfg.text;
  ctx.font = `bold ${player === HUMAN ? Math.floor(R * 0.85) : Math.floor(R * 0.68)}px -apple-system, sans-serif`;
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText(cfg.label, x, y + 1);

  ctx.restore();
}

function drawGhost(c) {
  if (c === null || busy || gameOver || turn !== HUMAN || board[0][c] !== EMPTY) return;
  const x = cx(c);
  const y = TOP / 2;
  const base = COLORS_CFG[HUMAN].base;

  ctx.save();
  ctx.beginPath();
  ctx.arc(x, y, R, 0, Math.PI * 2);
  ctx.strokeStyle = base;
  ctx.lineWidth = 3;
  ctx.stroke();

  ctx.beginPath();
  ctx.arc(x, y, R * 0.55, 0, Math.PI * 2);
  ctx.fillStyle = COLORS_CFG[HUMAN].dark;
  ctx.fill();

  ctx.beginPath();
  ctx.moveTo(x - 9, y + R + 8);
  ctx.lineTo(x + 9, y + R + 8);
  ctx.lineTo(x, y + R + 18);
  ctx.closePath();
  ctx.fillStyle = base;
  ctx.fill();
  ctx.restore();
}

function render() {
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  ctx.fillStyle = "#0b0f1a";
  ctx.fillRect(0, 0, canvas.width, canvas.height);

  drawGhost(hoverCol);

  const bx = PAD - 10;
  const by = TOP - 6;
  const bw = COLS * CELL + 20;
  const bh = ROWS * CELL + 16;

  roundRectPath(bx + 2, by + 12, bw - 4, bh, 30);
  ctx.fillStyle = "#070a14";
  ctx.fill();

  roundRectPath(bx, by, bw, bh, 30);
  ctx.fillStyle = "#16298a";
  ctx.fill();

  roundRectPath(bx + 3, by + 3, bw - 6, bh - 6, 28);
  ctx.fillStyle = "#2748c9";
  ctx.fill();

  for (let r = 0; r < ROWS; r++) {
    for (let c = 0; c < COLS; c++) {
      const x = cx(c);
      const y = cy(r);

      ctx.beginPath();
      ctx.arc(x, y, R + 4, 0, Math.PI * 2);
      ctx.fillStyle = "#0e1a5e";
      ctx.fill();

      ctx.beginPath();
      ctx.arc(x, y, R, 0, Math.PI * 2);
      ctx.fillStyle = "#0a1030";
      ctx.fill();

      if (board[r][c] !== EMPTY) {
        const isAnimatingTarget = animDisc && animDisc.row === r && animDisc.col === c;
        if (!isAnimatingTarget) {
          drawDisc(x, y, board[r][c]);
        }
      }
    }
  }

  if (animDisc) {
    drawDisc(cx(animDisc.col), animDisc.y, animDisc.player);
  }

  for (let c = 0; c < COLS; c++) {
    ctx.fillStyle = hoverCol === c && !busy && !gameOver && turn === HUMAN ? "#e8ecf8" : "#7d89a8";
    ctx.font = "13px -apple-system, sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(`Col ${c}`, cx(c), TOP + ROWS * CELL + 28);
  }

  if (winLine) {
    const ringW = 2 + (3 * (1 + Math.sin(pulseTick * 0.25))) / 2;
    ctx.save();
    for (const [r, c] of winLine.cells) {
      ctx.beginPath();
      ctx.arc(cx(c), cy(r), R + 5, 0, Math.PI * 2);
      ctx.strokeStyle = "#ffffff";
      ctx.lineWidth = ringW;
      ctx.stroke();
    }
    ctx.beginPath();
    winLine.cells.forEach(([r, c], idx) => {
      if (idx === 0) ctx.moveTo(cx(c), cy(r));
      else ctx.lineTo(cx(c), cy(r));
    });
    ctx.strokeStyle = "#ffffff";
    ctx.lineWidth = 5;
    ctx.lineCap = "round";
    ctx.stroke();
    ctx.restore();
  }
}

function updateScore() {
  scoreBar.innerHTML = `YOU ${score[HUMAN]} &nbsp;&nbsp;&nbsp; AI ${score[AI]} &nbsp;&nbsp;&nbsp; DRAWS ${score.draw}`;
}

function setStatus(text, color = "#e8ecf8") {
  statusBadge.textContent = text;
  statusBadge.style.color = color;
}

function animateDrop(r, c, player, onDone) {
  busy = true;
  const targetY = cy(r);
  animDisc = {
    row: r,
    col: c,
    player,
    y: TOP / 2,
    v: 0,
    bounces: 0,
  };

  function step() {
    if (!animDisc) return;
    animDisc.v += 2.0;
    let nextY = animDisc.y + animDisc.v;
    if (nextY >= targetY) {
      nextY = targetY;
      if (animDisc.bounces < 2 && Math.abs(animDisc.v) > 9) {
        animDisc.v = -animDisc.v * 0.28;
        animDisc.bounces += 1;
        animDisc.y = nextY;
        render();
        requestAnimationFrame(step);
      } else {
        animDisc = null;
        render();
        onDone();
      }
    } else {
      animDisc.y = nextY;
      render();
      requestAnimationFrame(step);
    }
  }

  requestAnimationFrame(step);
}

function afterMove(player) {
  busy = false;
  const win = findWinner(board);
  if (win) {
    gameOver = true;
    winLine = win;
    score[player] += 1;
    updateScore();
    if (player === HUMAN) {
      setStatus("🎉 You win!", COLORS_CFG[HUMAN].base);
    } else {
      setStatus(`🤖 AI (${currentHeuristic}) Wins!`, COLORS_CFG[AI].base);
    }
    render();
    return;
  }

  if (validMoves(board).length === 0) {
    gameOver = true;
    score.draw += 1;
    updateScore();
    setStatus("● It's a draw", "#7d89a8");
    render();
    return;
  }

  turn = player === HUMAN ? AI : HUMAN;
  if (turn === AI) {
    aiTurn();
  } else {
    setStatus("● Your turn", COLORS_CFG[HUMAN].base);
    render();
  }
}

function playMove(c, player) {
  const r = dropRow(board, c);
  if (r === null) return;
  board[r][c] = player;
  hoverCol = null;
  animateDrop(r, c, player, () => afterMove(player));
}

function aiTurn() {
  busy = true;
  setStatus(`● AI (${currentHeuristic}) thinking…`, COLORS_CFG[AI].base);
  render();
  setTimeout(() => {
    if (gameOver) return;
    const col = bestMove(board, currentHeuristic);
    playMove(col, AI);
  }, 350);
}

function newGame(first = false) {
  animDisc = null;
  winLine = null;
  gameOver = false;
  busy = false;
  hoverCol = null;
  board = createBoard();
  if (!first) {
    starter = starter === HUMAN ? AI : HUMAN;
  }
  turn = starter;
  updateScore();
  if (turn === HUMAN) {
    setStatus("● Your turn", COLORS_CFG[HUMAN].base);
    render();
  } else {
    aiTurn();
  }
}

function getCanvasCol(clientX) {
  const rect = canvas.getBoundingClientRect();
  if (rect.width === 0) return null;
  const scaleX = canvas.width / rect.width;
  const x = (clientX - rect.left) * scaleX;
  const c = Math.floor((x - PAD) / CELL);
  return c >= 0 && c < COLS ? c : null;
}

canvas.addEventListener("pointermove", (e) => {
  if (busy || gameOver || turn !== HUMAN) {
    hoverCol = null;
    render();
    return;
  }
  hoverCol = getCanvasCol(e.clientX);
  render();
});

canvas.addEventListener("pointerleave", () => {
  hoverCol = null;
  render();
});

canvas.addEventListener("click", (e) => {
  if (busy || gameOver || turn !== HUMAN) return;
  const c = getCanvasCol(e.clientX);
  if (c === null || board[0][c] !== EMPTY) return;
  playMove(c, HUMAN);
});

chips.forEach((chip) => {
  chip.addEventListener("click", () => {
    currentHeuristic = chip.dataset.heur;
    chips.forEach((item) => item.classList.remove("active"));
    chip.classList.add("active");
  });
});

newGameBtn.addEventListener("click", () => newGame(false));

setInterval(() => {
  if (winLine) {
    pulseTick += 1;
    render();
  }
}, 30);

newGame(true);
