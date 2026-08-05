from IPython.display import HTML, display
import html

game_html = """
<!DOCTYPE html>
<html>
<head>
<style>
    body {
        margin: 0;
        font-family: Arial, sans-serif;
        background: #f4f7fb;
    }

    .maze-app {
        max-width: 720px;
        margin: 15px auto;
        text-align: center;
        padding: 15px;
    }

    h2 {
        margin: 5px 0 8px;
        color: #1f2937;
    }

    p {
        margin: 0 0 12px;
        color: #374151;
    }

    canvas {
        background: white;
        border: 4px solid #111827;
        border-radius: 8px;
        outline: none;
        cursor: pointer;
    }

    .buttons {
        margin-top: 12px;
        display: flex;
        justify-content: center;
        gap: 10px;
        flex-wrap: wrap;
    }

    button {
        font-size: 18px;
        padding: 10px 18px;
        border: none;
        border-radius: 8px;
        cursor: pointer;
        background: #2563eb;
        color: white;
        font-weight: bold;
    }

    .solve {
        background: #16a34a;
    }

    .refresh {
        background: #f59e0b;
    }

    #status {
        margin-top: 10px;
        font-size: 18px;
        font-weight: bold;
        color: #047857;
        min-height: 25px;
    }
</style>
</head>

<body>
<div class="maze-app">
    <h2>Manual Maze Solver</h2>
    <p>Use arrow keys to play. Click the blue circle or press Solve to auto-solve.</p>

    <canvas id="mazeCanvas" width="510" height="510" tabindex="0"></canvas>

    <div class="buttons">
        <button onclick="movePlayer(0, -1)">↑</button>
    </div>

    <div class="buttons">
        <button onclick="movePlayer(-1, 0)">←</button>
        <button onclick="movePlayer(0, 1)">↓</button>
        <button onclick="movePlayer(1, 0)">→</button>
        <button class="solve" onclick="autoSolve()">Solve</button>
        <button class="refresh" onclick="refreshMaze()">Refresh</button>
    </div>

    <div id="status"></div>
</div>

<script>
const ROWS = 17;
const COLS = 17;

let canvas = document.getElementById("mazeCanvas");
let ctx = canvas.getContext("2d");
let statusText = document.getElementById("status");

let maze;
let player;
let end;
let solving = false;
let cellSize = canvas.width / COLS;

function shuffle(array) {
    for (let i = array.length - 1; i > 0; i--) {
        let j = Math.floor(Math.random() * (i + 1));
        [array[i], array[j]] = [array[j], array[i]];
    }
}

function generateMaze() {
    maze = Array.from({ length: ROWS }, () => Array(COLS).fill(1));

    function carve(r, c) {
        maze[r][c] = 0;
        let directions = [[0, 2], [0, -2], [2, 0], [-2, 0]];
        shuffle(directions);

        for (let [dr, dc] of directions) {
            let nr = r + dr;
            let nc = c + dc;

            if (nr > 0 && nr < ROWS - 1 && nc > 0 && nc < COLS - 1 && maze[nr][nc] === 1) {
                maze[r + dr / 2][c + dc / 2] = 0;
                carve(nr, nc);
            }
        }
    }

    carve(1, 1);
    player = { x: 1, y: 1 };
    end = { x: COLS - 2, y: ROWS - 2 };
    maze[end.y][end.x] = 0;
}

function drawMaze(path = []) {
    ctx.clearRect(0, 0, canvas.width, canvas.height);

    for (let y = 0; y < ROWS; y++) {
        for (let x = 0; x < COLS; x++) {
            ctx.fillStyle = maze[y][x] === 1 ? "#111827" : "#ffffff";
            ctx.fillRect(x * cellSize, y * cellSize, cellSize, cellSize);
            ctx.strokeStyle = "#d1d5db";
            ctx.strokeRect(x * cellSize, y * cellSize, cellSize, cellSize);
        }
    }

    for (let step of path) {
        ctx.fillStyle = "#fde68a";
        ctx.fillRect(step.x * cellSize, step.y * cellSize, cellSize, cellSize);
    }

    ctx.fillStyle = "#22c55e";
    ctx.fillRect(end.x * cellSize, end.y * cellSize, cellSize, cellSize);

    ctx.fillStyle = "#2563eb";
    ctx.beginPath();
    ctx.arc(
        player.x * cellSize + cellSize / 2,
        player.y * cellSize + cellSize / 2,
        cellSize * 0.35,
        0,
        Math.PI * 2
    );
    ctx.fill();

    if (player.x === end.x && player.y === end.y) {
        statusText.innerText = "Maze solved!";
    }
}

function movePlayer(dx, dy) {
    if (solving) return;

    let nx = player.x + dx;
    let ny = player.y + dy;

    if (nx >= 0 && nx < COLS && ny >= 0 && ny < ROWS && maze[ny][nx] === 0) {
        player.x = nx;
        player.y = ny;
        statusText.innerText = "";
        drawMaze();
    }

    canvas.focus();
}

function findPath() {
    let queue = [{ x: player.x, y: player.y, path: [{ x: player.x, y: player.y }] }];
    let visited = new Set([player.x + "," + player.y]);
    let directions = [[0, -1], [0, 1], [-1, 0], [1, 0]];

    while (queue.length > 0) {
        let current = queue.shift();

        if (current.x === end.x && current.y === end.y) {
            return current.path;
        }

        for (let [dx, dy] of directions) {
            let nx = current.x + dx;
            let ny = current.y + dy;
            let key = nx + "," + ny;

            if (
                nx >= 0 && nx < COLS &&
                ny >= 0 && ny < ROWS &&
                maze[ny][nx] === 0 &&
                !visited.has(key)
            ) {
                visited.add(key);
                queue.push({
                    x: nx,
                    y: ny,
                    path: current.path.concat([{ x: nx, y: ny }])
                });
            }
        }
    }

    return [];
}

async function autoSolve() {
    if (solving) return;

    let path = findPath();
    solving = true;
    statusText.innerText = "Solving...";

    for (let i = 0; i < path.length; i++) {
        player.x = path[i].x;
        player.y = path[i].y;
        drawMaze(path.slice(0, i + 1));
        await new Promise(resolve => setTimeout(resolve, 80));
    }

    solving = false;
    statusText.innerText = "Maze solved!";
    canvas.focus();
}

function refreshMaze() {
    if (solving) return;

    generateMaze();
    statusText.innerText = "";
    drawMaze();
    canvas.focus();
}

canvas.addEventListener("click", function(event) {
    let rect = canvas.getBoundingClientRect();
    let x = Math.floor((event.clientX - rect.left) / cellSize);
    let y = Math.floor((event.clientY - rect.top) / cellSize);

    if (x === player.x && y === player.y) {
        autoSolve();
    }

    canvas.focus();
});

document.addEventListener("keydown", function(event) {
    if (event.key === "ArrowUp") {
        event.preventDefault();
        movePlayer(0, -1);
    } else if (event.key === "ArrowDown") {
        event.preventDefault();
        movePlayer(0, 1);
    } else if (event.key === "ArrowLeft") {
        event.preventDefault();
        movePlayer(-1, 0);
    } else if (event.key === "ArrowRight") {
        event.preventDefault();
        movePlayer(1, 0);
    }
});

generateMaze();
drawMaze();
canvas.focus();
</script>
</body>
</html>
"""

display(HTML(
    f'<iframe srcdoc="{html.escape(game_html)}" '
    f'width="760" height="720" style="border:none;"></iframe>'
))
