from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from threading import RLock
from typing import Any
from uuid import UUID, uuid4

from app.chess.engine import IllegalMoveError, apply_uci_move, initial_position


class GameServiceError(Exception):
    """Base error for game service operations."""


class GameNotFoundError(GameServiceError):
    pass


class GameAccessError(GameServiceError):
    pass


class GameConflictError(GameServiceError):
    pass


class GameFinishedError(GameServiceError):
    pass


@dataclass(frozen=True)
class GameMove:
    ply: int
    version: int
    player_id: str
    client_move_id: str
    uci: str
    san: str
    fen_after: str
    created_at: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class Game:
    id: str
    white_player_id: str
    black_player_id: str
    initial_fen: str
    current_fen: str
    side_to_move: str = "white"
    status: str = "active"
    result: str | None = None
    termination: str | None = None
    version: int = 0
    moves: list[GameMove] = field(default_factory=list)
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    finished_at: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "white_player_id": self.white_player_id,
            "black_player_id": self.black_player_id,
            "initial_fen": self.initial_fen,
            "current_fen": self.current_fen,
            "side_to_move": self.side_to_move,
            "status": self.status,
            "result": self.result,
            "termination": self.termination,
            "version": self.version,
            "moves": [move.to_dict() for move in self.moves],
            "created_at": self.created_at,
            "finished_at": self.finished_at,
        }


class InMemoryGameRepository:
    """Development-only repository. Data is lost when the process restarts."""

    def __init__(self) -> None:
        self.games: dict[str, Game] = {}
        self.lock = RLock()

    def get(self, game_id: str) -> Game | None:
        return self.games.get(game_id)

    def add(self, game: Game) -> None:
        self.games[game.id] = game


class GameService:
    def __init__(self, repository: InMemoryGameRepository | None = None) -> None:
        self.repository = repository or InMemoryGameRepository()
        self._idempotency: dict[tuple[str, str], tuple[str, str, GameMove]] = {}

    def create_game(self, white_player_id: str, black_player_id: str) -> dict[str, Any]:
        white = self._validate_player_id(white_player_id)
        black = self._validate_player_id(black_player_id)
        if white == black:
            raise GameConflictError("A player cannot play against themselves.")

        fen = initial_position()
        game = Game(
            id=str(uuid4()),
            white_player_id=white,
            black_player_id=black,
            initial_fen=fen,
            current_fen=fen,
        )
        with self.repository.lock:
            self.repository.add(game)
            return game.to_dict()

    def get_game(self, game_id: str) -> dict[str, Any]:
        with self.repository.lock:
            game = self._get_game(game_id)
            return game.to_dict()

    def apply_move(
        self,
        game_id: str,
        player_id: str,
        uci: str,
        expected_version: int,
        client_move_id: str,
    ) -> dict[str, Any]:
        player = self._validate_player_id(player_id)
        move_id = self._validate_move_id(client_move_id)
        if not isinstance(expected_version, int) or isinstance(expected_version, bool) or expected_version < 0:
            raise GameConflictError("expected_version must be a non-negative integer.")
        if not isinstance(uci, str) or not uci:
            raise IllegalMoveError("Move must be valid UCI notation.")

        with self.repository.lock:
            game = self._get_game(game_id)
            idem_key = (game_id, move_id)
            previous = self._idempotency.get(idem_key)
            if previous is not None:
                previous_player, previous_uci, previous_move = previous
                if previous_player != player or previous_uci != uci:
                    raise GameConflictError("client_move_id was already used for a different move.")
                return {"game": game.to_dict(), "move": previous_move.to_dict(), "duplicate": True}

            if game.status != "active":
                raise GameFinishedError("Game is already finished.")
            if expected_version != game.version:
                raise GameConflictError("Game version is stale.")
            expected_player = game.white_player_id if game.side_to_move == "white" else game.black_player_id
            if player != expected_player:
                raise GameAccessError("It is not this player's turn.")

            result = apply_uci_move(game.current_fen, uci)
            ply = len(game.moves) + 1
            next_version = game.version + 1
            record = GameMove(
                ply=ply,
                version=next_version,
                player_id=player,
                client_move_id=move_id,
                uci=result.uci,
                san=result.san,
                fen_after=result.fen,
                created_at=datetime.now(timezone.utc).isoformat(),
            )
            game.current_fen = result.fen
            game.side_to_move = result.turn
            game.version = next_version
            game.moves.append(record)

            if result.is_game_over:
                game.status = "finished"
                game.termination = result.outcome["termination"] if result.outcome else "unknown"
                winner = result.outcome["winner"] if result.outcome else None
                game.result = (
                    "white_win" if winner == "white"
                    else "black_win" if winner == "black"
                    else "draw"
                )
                game.finished_at = datetime.now(timezone.utc).isoformat()

            self._idempotency[idem_key] = (player, uci, record)
            return {"game": game.to_dict(), "move": record.to_dict(), "duplicate": False}

    def _get_game(self, game_id: str) -> Game:
        try:
            UUID(game_id)
        except (ValueError, TypeError, AttributeError) as exc:
            raise GameNotFoundError("Game was not found.") from exc
        game = self.repository.get(game_id)
        if game is None:
            raise GameNotFoundError("Game was not found.")
        return game

    @staticmethod
    def _validate_player_id(player_id: str) -> str:
        if not isinstance(player_id, str) or not player_id.strip():
            raise GameConflictError("Player ID is required.")
        return player_id.strip()

    @staticmethod
    def _validate_move_id(move_id: str) -> str:
        if not isinstance(move_id, str) or not move_id.strip() or len(move_id) > 128:
            raise GameConflictError("client_move_id must contain 1 to 128 characters.")
        return move_id.strip()
