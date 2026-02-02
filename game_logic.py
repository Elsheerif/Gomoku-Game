import numpy as np
import time
import sys
from typing import List, Tuple, Optional

class GomokuGame:
    """Represents the Gomoku game with board state and game logic."""
    def __init__(self, board_size: int = 15):
        self.board_size = board_size
        self.board = np.zeros((board_size, board_size), dtype=int)
        self.current_player = 1  # 1 for X, 2 for O
        self.moves_history = []

    def reset(self) -> None:
        """Reset the game board to initial state."""
        self.board.fill(0)
        self.current_player = 1
        self.moves_history.clear()

    def make_move(self, row: int, col: int) -> bool:
        """Make a move if valid."""
        if not self.is_valid_move(row, col):
            return False
        self.board[row, col] = self.current_player
        self.moves_history.append((row, col, self.current_player))
        self.current_player = 3 - self.current_player
        return True

    def is_valid_move(self, row: int, col: int) -> bool:
        """Check if a move is valid."""
        return (0 <= row < self.board_size and
                0 <= col < self.board_size and
                self.board[row, col] == 0)

    def get_valid_moves(self) -> List[Tuple[int, int]]:
        """Get all valid moves."""
        return [(r, c) for r in range(self.board_size)
                for c in range(self.board_size) if self.is_valid_move(r, c)]

    def is_game_over(self) -> Tuple[bool, int]:
        """Check if the game is over."""
        for player in [1, 2]:
            if self.check_win(player):
                return True, player
        return (True, 0) if not self.get_valid_moves() else (False, 0)

    def check_win(self, player: int) -> bool:
        """Check if the player has won."""
        directions = [(1, 0), (0, 1), (1, 1), (1, -1)]
        for row in range(self.board_size):
            for col in range(self.board_size):
                if self.board[row, col] == player:
                    for dr, dc in directions:
                        if self.check_line(row, col, dr, dc, player):
                            return True
        return False

    def check_line(self, row: int, col: int, dr: int, dc: int, player: int) -> bool:
        """Check for 5 consecutive pieces in a direction."""
        for i in range(5):
            r, c = row + dr * i, col + dc * i
            if not (0 <= r < self.board_size and 0 <= c < self.board_size and self.board[r, c] == player):
                return False
        return True

    def is_within_bounds(self, row: int, col: int) -> bool:
        """Check if a position is within bounds."""
        return 0 <= row < self.board_size and 0 <= col < self.board_size

    def get_neighbors(self, row: int, col: int, distance: int) -> List[Tuple[int, int]]:
        """Get neighboring positions within distance."""
        neighbors = []
        for dr in range(-distance, distance + 1):
            for dc in range(-distance, distance + 1):
                if dr == 0 and dc == 0:
                    continue
                r, c = row + dr, col + dc
                if self.is_within_bounds(r, c):
                    neighbors.append((r, c))
        return neighbors

    def get_empty_adjacent_positions(self, distance: int = 1) -> List[Tuple[int, int]]:
        """Get empty positions near played stones."""
        if not self.moves_history:
            center = self.board_size // 2
            return [(center, center)]
        empty_positions = set()
        for row, col, _ in self.moves_history:
            for r, c in self.get_neighbors(row, col, distance):
                if self.board[r, c] == 0:
                    empty_positions.add((r, c))
        return list(empty_positions) or self.get_valid_moves()

class GomokuAI:
    """AI player for Gomoku using Minimax or Alpha-Beta pruning."""
    def __init__(self, player: int, algorithm: str = "minimax", depth: int = 2):
        self.player = player
        self.opponent = 3 - player
        self.algorithm = algorithm.lower()
        self.max_depth = depth
        self.positions_evaluated = 0

    def copy_game(self, game: GomokuGame) -> GomokuGame:
        """Create a copy of the game state."""
        game_copy = GomokuGame(game.board_size)
        game_copy.board = game.board.copy()
        game_copy.current_player = game.current_player
        game_copy.moves_history = game.moves_history.copy()
        return game_copy

    def get_move(self, game: GomokuGame) -> Tuple[int, int]:
        """Get the best move using the specified algorithm."""
        self.positions_evaluated = 0
        start_time = time.time()
        move = (self.minimax_move if self.algorithm == "minimax" else
                self.alpha_beta_move)(game)
        print(f"AI {self.player} ({self.algorithm}) evaluated {self.positions_evaluated} positions in {time.time() - start_time:.2f} seconds — Chose move: {move}")
        return move

    def evaluate_moves(self, game: GomokuGame, depth: int, alpha: float, beta: float, is_maximizing: bool) -> Tuple[float, float, float]:
        """Evaluate moves for minimax or alpha-beta."""
        best_score = float('-inf') if is_maximizing else float('inf')
        valid_moves = game.get_empty_adjacent_positions(distance=1)
        for row, col in valid_moves:
            game_copy = self.copy_game(game)
            game_copy.make_move(row, col)
            score = self.alpha_beta(game_copy, depth - 1, alpha, beta, not is_maximizing) if self.algorithm == "alphabeta" else self.minimax(game_copy, depth - 1, not is_maximizing)
            if is_maximizing:
                best_score = max(best_score, score)
                alpha = max(alpha, best_score)
            else:
                best_score = min(best_score, score)
                beta = min(beta, best_score)
            if self.algorithm == "alphabeta" and beta <= alpha:
                break
        return best_score, alpha, beta

    def minimax_move(self, game: GomokuGame) -> Tuple[int, int]:
        """Get the best move using Minimax."""
        best_score = float('-inf')
        best_move = None
        for row, col in game.get_empty_adjacent_positions(distance=2):
            game_copy = self.copy_game(game)
            game_copy.make_move(row, col)
            score = self.minimax(game_copy, self.max_depth - 1, False)
            if score > best_score:
                best_score = score
                best_move = (row, col)
        return best_move

    def minimax(self, game: GomokuGame, depth: int, is_maximizing: bool) -> float:
        """Minimax algorithm for move evaluation."""
        self.positions_evaluated += 1
        if game.is_game_over()[0] or depth == 0:
            return self.evaluate(game)
        best_score, _, _ = self.evaluate_moves(game, depth, float('-inf'), float('inf'), is_maximizing)
        return best_score

    def alpha_beta_move(self, game: GomokuGame) -> Tuple[int, int]:
        """Get the best move using Alpha-Beta."""
        best_score = float('-inf')
        best_move = None
        alpha = float('-inf')
        for row, col in game.get_empty_adjacent_positions(distance=2):
            game_copy = self.copy_game(game)
            game_copy.make_move(row, col)
            score = self.alpha_beta(game_copy, self.max_depth - 1, alpha, float('inf'), False)
            if score > best_score:
                best_score = score
                best_move = (row, col)
            alpha = max(alpha, best_score)
        return best_move

    def alpha_beta(self, game: GomokuGame, depth: int, alpha: float, beta: float, is_maximizing: bool) -> float:
        """Alpha-Beta pruning algorithm."""
        self.positions_evaluated += 1
        if game.is_game_over()[0] or depth == 0:
            return self.evaluate(game)
        best_score, _, _ = self.evaluate_moves(game, depth, alpha, beta, is_maximizing)
        return best_score

    def evaluate(self, game: GomokuGame) -> float:
        """Evaluate the current game state."""
        game_over, winner = game.is_game_over()
        if game_over:
            if winner == self.player:
                return 10000
            elif winner == self.opponent:
                return -10000
            return 0
        return self.evaluate_board(game.board, self.player) - self.evaluate_board(game.board, self.opponent)

    def get_lines(self, board: np.ndarray) -> List[np.ndarray]:
        """Extract all lines (rows, columns, diagonals)."""
        lines = [board[row, :] for row in range(board.shape[0])]
        lines += [board[:, col] for col in range(board.shape[1])]
        size = board.shape[0]
        for i in range(-size + 5, size - 4):
            diag = np.diag(board, i)
            if len(diag) >= 5:
                lines.append(diag)
        for i in range(-size + 5, size - 4):
            diag = np.diag(np.fliplr(board), i)
            if len(diag) >= 5:
                lines.append(diag)
        return lines

    def evaluate_board(self, board: np.ndarray, player: int) -> float:
        """Evaluate the board for a player."""
        return sum(self.evaluate_line(line, player) for line in self.get_lines(board))

    def evaluate_line(self, line: np.ndarray, player: int) -> float:
        """Evaluate a line for a player."""
        score = 0
        line_str = ''.join(map(str, line))
        patterns = {
            str(player) * 5: 1000,
            f"0{str(player) * 4}0": 100,
            f"{str(player) * 4}0": 10,
            f"0{str(player) * 4}": 10,
            f"0{str(player) * 3}0": 5,
            f"{str(player) * 3}0": 1,
            f"0{str(player) * 3}": 1,
            f"0{str(player) * 2}0": 0.5,
        }
        for pattern, value in patterns.items():
            if pattern in line_str:
                score += value
        return score 