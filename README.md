# Gomoku Game

A desktop Gomoku game built with Python and Tkinter. Play as X against an AI opponent, or watch two AI players compete on a 15-by-15 board.

## Features

- Human vs. AI and AI vs. AI game modes
- AI opponents using Minimax or Alpha-Beta pruning
- Five-in-a-row win detection in horizontal, vertical, and diagonal directions
- Turn and elapsed-time counters for both players
- Restart and end-game controls
- Hover indicator for selecting an open board position

## Requirements

- Python 3
- Tkinter (included with most standard Python installations)
- NumPy

On some Linux distributions, Tkinter is installed separately as `python3-tk`.

## Getting started

Install NumPy:

```bash
python -m pip install numpy
```

Start the game from the project directory:

```bash
python "GomokuGame v2.py"
```

On Windows, you can use the Python launcher if `python` is not on your PATH:

```powershell
py "GomokuGame v2.py"
```

## How to play

1. Choose **Human vs AI** or **AI vs AI** from the mode menu.
2. Select **Start Game**.
3. In Human vs. AI mode, click an empty board position to place X. The AI responds as O.
4. The first player to place five or more consecutive stones in a row, column, or diagonal wins. The game reports a draw if the board fills without a winner.

Use **Restart** to begin a new game and **End Game** to stop the current one.

## AI configuration

The desktop interface sets a 15-by-15 board, search depth of 2, and the algorithms for each mode in `GomokuGame v2.py`. The reusable AI and game rules are implemented in `game_logic.py`.

## Project structure

```text
Gomoku-Game/
|-- game_logic.py      # Board rules, win detection, and AI search
|-- GomokuGame v2.py   # Tkinter desktop interface
`-- README.md
```
