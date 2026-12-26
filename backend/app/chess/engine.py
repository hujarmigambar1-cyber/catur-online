from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

import chess


class InvalidPositionError(ValueError):
    """Raised when a FEN string does not describe a valid chess position."""


class IllegalMoveError(ValueError):
    """Raised when a move is malformed or illegal in the supplied position."""


@dataclass(frozen=True)
class MoveResult:
    fen: str
    uci: str
    san: str
    turn: str
    is_check: bool
    is_checkmate: bool
    is_stalemate: bool
    is_game_over: bool
    can_claim_draw: bool
    outcome: dict[str, str | None] | None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def board_from_fen(fen: str | None = None) -> chess.Board:
    """Build and validate a board. None selects the standard initial position."""
    try:
        board = chess.Board(fen) if fen else chess.Board()
    except (ValueError, TypeError) as exc:
        raise InvalidPositionError("FEN is malformed.") from exc

    if not board.is_valid():
        raise InvalidPositionError("FEN does not describe a valid chess position.")

    return board


def initial_position() -> str:
    """Return the standard initial position in FEN notation."""
    return chess.Board().fen()


def get_legal_moves(fen: str | None = None) -> list[str]:
    """Return all legal moves in UCI notation for a valid position."""
    board = board_from_fen(fen)
    return sorted(move.uci() for move in board.legal_moves)


def apply_uci_move(fen: str, uci: str) -> MoveResult:
    """Validate and apply one UCI move to a position.

    The caller must load FEN from trusted server-side game state. A client must
    never be allowed to choose the authoritative FEN submitted to this function.
    """
    board = board_from_fen(fen)

    try:
        move = chess.Move.from_uci(uci)
    except (ValueError, TypeError) as exc:
        raise IllegalMoveError("Move must be valid UCI notation.") from exc

    if move not in board.legal_moves:
        raise IllegalMoveError("Move is not legal in the current position.")

    san = board.san(move)
    board.push(move)

    outcome = board.outcome(claim_draw=False)
    outcome_data = None
    if outcome is not None:
        outcome_data = {
            "termination": outcome.termination.name.lower(),
            "winner": (
                "white" if outcome.winner is chess.WHITE
                else "black" if outcome.winner is chess.BLACK
                else None
            ),
        }

    return MoveResult(
        fen=board.fen(),
        uci=move.uci(),
        san=san,
        turn="white" if board.turn is chess.WHITE else "black",
        is_check=board.is_check(),
        is_checkmate=board.is_checkmate(),
        is_stalemate=board.is_stalemate(),
        is_game_over=outcome is not None,
        can_claim_draw=board.can_claim_draw(),
        outcome=outcome_data,
    )
