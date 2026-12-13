const ROWS = 6;
const COLS = 7;
const EMPTY = 0;
const HUMAN = 1;
const AI = 2;
const DEPTH = 3;

let board = [];
let currentPlayer = HUMAN;
let gameOver = false;

const boardGridEl = document.getElementById("boardGrid");
const statusBarEl = document.getElementById("statusBar");
const heuristicSelectEl = document.getElementById("heuristicSelect");
const newGameBtnEl = document.getElementById("newGameBtn");

function createEmptyBoard() {
  return Array.from({ length: ROWS }, () => Array(COLS).fill(EMPTY));
}

function cloneBoard(b) {
  return b.map((r) => [...r]);
}

function getValidMoves(b) {
  const moves = [];
  for (let c = 0; c < COLS; c++) {
    if (b[0][c] === EMPTY) moves.push(c);
  }
  return moves;
}

function getNextOpenRow(b, col) {
  for (let r = ROWS - 1; r >= 0; r--) {
    if (b[r][col] === EMPTY) return r;
  }
  return -1;
}

function checkWin(b, player) {
  for (let r = 0; r < ROWS; r++) {
    for (let c = 0; c < COLS - 3; c++) {
      if ([0, 1, 2, 3].every((i) => b[r][c + i] === player)) return true;
    }
  }
  for (let c = 0; c < COLS; c++) {
    for (let r = 0; r < ROWS - 3; r++) {
      if ([0, 1, 2, 3].every((i) => b[r + i][c] === player)) return true;
    }
  }
  for (let r = 0; r < ROWS - 3; r++) {
    for (let c = 0; c < COLS - 3; c++) {
      if ([0, 1, 2, 3].every((i) => b[r + i][c + i] === player)) return true;
    }
  }
  for (let r = 3; r < ROWS; r++) {
    for (let c = 0; c < COLS - 3; c++) {
      if ([0, 1, 2, 3].every((i) => b[r - i][c + i] === player)) return true;
    }
  }
  return false;
}

function isBoardFull(b) {
  return getValidMoves(b).length === 0;
}

function scoreWindow(window, player, weights) {
  const opp = player === AI ? HUMAN : AI;
  let score = 0;
  const pCount = window.filter((v) => v === player).length;
  const oCount = window.filter((v) => v === opp).length;
  const eCount = window.filter((v) => v === EMPTY).length;

  if (pCount === 4) score += 100000;
  else if (pCount === 3 && eCount === 1) score += weights.three;
  else if (pCount === 2 && eCount === 2) score += weights.two;

  if (oCount === 3 && eCount === 1) score -= weights.oppThree;
  else if (oCount === 2 && eCount === 2) score -= weights.oppTwo;

  return score;
}

function getWeights(name) {
  if (name === "offensive") {
    return { center: 4, two: 10, three: 35, oppThree: 10, oppTwo: 1, inner: 0 };
  }
  if (name === "defensive") {
    return { center: 3, two: 3, three: 12, oppThree: 50, oppTwo: 12, inner: 0 };
  }
  if (name === "positional") {
    return { center: 14, two: 5, three: 14, oppThree: 16, oppTwo: 4, inner: 2 };
  }
  return { center: 6, two: 4, three: 15, oppThree: 18, oppTwo: 3, inner: 0 };
}

function evaluateBoard(b, player, heuristicName) {
  const opp = player === AI ? HUMAN : AI;
  if (checkWin(b, player)) return 1000000;
  if (checkWin(b, opp)) return -1000000;

  const w = getWeights(heuristicName);
  let score = 0;

  const centerCol = Math.floor(COLS / 2);
  let centerCount = 0;
  for (let r = 0; r < ROWS; r++) {
    if (b[r][centerCol] === player) centerCount++;
  }
  score += centerCount * w.center;

  for (let r = 0; r < ROWS; r++) {
    for (let c = 0; c < COLS - 3; c++) {
      score += scoreWindow([b[r][c], b[r][c + 1], b[r][c + 2], b[r][c + 3]], player, w);
    }
  }
  for (let c = 0; c < COLS; c++) {
    for (let r = 0; r < ROWS - 3; r++) {
      score += scoreWindow([b[r][c], b[r + 1][c], b[r + 2][c], b[r + 3][c]], player, w);
    }
  }
  for (let r = 0; r < ROWS - 3; r++) {
    for (let c = 0; c < COLS - 3; c++) {
      score += scoreWindow([b[r][c], b[r + 1][c + 1], b[r + 2][c + 2], b[r + 3][c + 3]], player, w);
    }
  }
  for (let r = 3; r < ROWS; r++) {
    for (let c = 0; c < COLS - 3; c++) {
      score += scoreWindow([b[r][c], b[r - 1][c + 1], b[r - 2][c + 2], b[r - 3][c + 3]], player, w);
    }
  }

  if (w.inner > 0) {
    for (let r = 0; r < ROWS; r++) {
      for (const c of [2, 3, 4]) {
        if (b[r][c] === player) score += w.inner;
        else if (b[r][c] === opp) score -= w.inner;
      }
    }
  }

  return score;
}

function minimax(b, depth, alpha, beta, maximizing, rootPlayer, heuristicName) {
  const opp = rootPlayer === AI ? HUMAN : AI;
  const validMoves = getValidMoves(b);
  const terminal = checkWin(b, AI) || checkWin(b, HUMAN) || isBoardFull(b);

  if (depth === 0 || terminal) {
    if (terminal) {
      if (checkWin(b, rootPlayer)) return { col: null, score: 1000000 + depth * 1000 };
      if (checkWin(b, opp)) return { col: null, score: -1000000 - depth * 1000 };
      return { col: null, score: 0 };
    }
    return { col: null, score: evaluateBoard(b, rootPlayer, heuristicName) };
  }

  const ordered = [...validMoves].sort((a, bCol) => Math.abs(3 - a) - Math.abs(3 - bCol));

  if (maximizing) {
    let value = -Infinity;
    let bestCol = ordered[0];
    for (const col of ordered) {
      const row = getNextOpenRow(b, col);
      const next = cloneBoard(b);
      next[row][col] = rootPlayer;
      const res = minimax(next, depth - 1, alpha, beta, false, rootPlayer, heuristicName);
      if (res.score > value) {
        value = res.score;
        bestCol = col;
      }
      alpha = Math.max(alpha, value);
      if (alpha >= beta) break;
    }
    return { col: bestCol, score: value };
  } else {
    let value = Infinity;
    let bestCol = ordered[0];
    for (const col of ordered) {
      const row = getNextOpenRow(b, col);
      const next = cloneBoard(b);
      next[row][col] = opp;
      const res = minimax(next, depth - 1, alpha, beta, true, rootPlayer, heuristicName);
      if (res.score < value) {
        value = res.score;
        bestCol = col;
      }
      beta = Math.min(beta, value);
      if (alpha >= beta) break;
    }
    return { col: bestCol, score: value };
  }
}

function renderBoard() {
  boardGridEl.innerHTML = "";
  for (let r = 0; r < ROWS; r++) {
    for (let c = 0; c < COLS; c++) {
      const cell = document.createElement("button");
      cell.type = "button";
      cell.className = "cell";
      if (board[r][c] === HUMAN) cell.classList.add("p1");
      if (board[r][c] === AI) cell.classList.add("p2");
      cell.addEventListener("click", () => handleHumanMove(c));
      boardGridEl.appendChild(cell);
    }
  }
}

function handleHumanMove(col) {
  if (gameOver || currentPlayer !== HUMAN) return;
  const row = getNextOpenRow(board, col);
  if (row === -1) {
    statusBarEl.textContent = `Column ${col} is full. Choose another column.`;
    return;
  }

  board[row][col] = HUMAN;
  renderBoard();

  if (checkWin(board, HUMAN)) {
    statusBarEl.textContent = "You Win! Click New Game to play again.";
    gameOver = true;
    return;
  }
  if (isBoardFull(board)) {
    statusBarEl.textContent = "Game Over: Draw!";
    gameOver = true;
    return;
  }

  currentPlayer = AI;
  const hName = heuristicSelectEl.value;
  statusBarEl.textContent = `SHIRU (${hName}) is thinking...`;

  setTimeout(() => {
    const aiMove = minimax(board, DEPTH, -Infinity, Infinity, true, AI, hName).col;
    if (aiMove !== null) {
      const aiRow = getNextOpenRow(board, aiMove);
      if (aiRow !== -1) board[aiRow][aiMove] = AI;
    }
    renderBoard();

    if (checkWin(board, AI)) {
      statusBarEl.textContent = `SHIRU (${hName}) Wins! Click New Game to play again.`;
      gameOver = true;
      return;
    }
    if (isBoardFull(board)) {
      statusBarEl.textContent = "Game Over: Draw!";
      gameOver = true;
      return;
    }

    currentPlayer = HUMAN;
    statusBarEl.textContent = "Your Turn (Player 1)";
  }, 120);
}

function resetGame() {
  board = createEmptyBoard();
  currentPlayer = HUMAN;
  gameOver = false;
  statusBarEl.textContent = "Your Turn (Player 1)";
  renderBoard();
}

newGameBtnEl.addEventListener("click", resetGame);
heuristicSelectEl.addEventListener("change", resetGame);

resetGame();
