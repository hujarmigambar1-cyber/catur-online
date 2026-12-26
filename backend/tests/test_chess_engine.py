import pytest

from app.chess.engine import (
    IllegalMoveError,
    InvalidPositionError,
    apply_uci_move,
    board_from_fen,
    get_legal_moves,
    initial_position,
)


def test_initial_position_has_twenty_legal_moves() -> None:
    assert len(get_legal_moves()) == 20
    assert initial_position() == board_from_fen().fen()


def test_legal_move_returns_updated_position_and_notation() -> None:
    result = apply_uci_move(initial_position(), "e2e4")

    assert result.uci == "e2e4"
    assert result.san == "e4"
    assert result.turn == "black"
    assert result.is_game_over is False
    assert result.fen.startswith("rnbqkbnr/pppppppp/8/8/4P3/")


def test_illegal_move_is_rejected() -> None:
    with pytest.raises(IllegalMoveError):
        apply_uci_move(initial_position(), "e2e5")


def test_malformed_uci_is_rejected() -> None:
    with pytest.raises(IllegalMoveError):
        apply_uci_move(initial_position(), "not-a-move")


def test_invalid_fen_is_rejected() -> None:
    with pytest.raises(InvalidPositionError):
        board_from_fen("this is not fen")


def test_fools_mate_is_detected_as_checkmate() -> None:
    fen = initial_position()
    for move in ("f2f3", "e7e5", "g2g4"):
        fen = apply_uci_move(fen, move).fen

    result = apply_uci_move(fen, "d8h4")

    assert result.is_check is True
    assert result.is_checkmate is True
    assert result.is_game_over is True
    assert result.outcome == {"termination": "checkmate", "winner": "black"}


def test_castling_is_legal_and_notated() -> None:
    fen = initial_position()
    for move in ("e2e4", "e7e5", "g1f3", "b8c6", "f1e2", "g8f6"):
        fen = apply_uci_move(fen, move).fen

    result = apply_uci_move(fen, "e1g1")

    assert result.san == "O-O"
    assert result.turn == "black"


def test_en_passant_is_legal() -> None:
    fen = initial_position()
    for move in ("e2e4", "a7a6", "e4e5", "d7d5"):
        fen = apply_uci_move(fen, move).fen

    result = apply_uci_move(fen, "e5d6")

    assert result.san == "exd6"
    assert result.turn == "black"


def test_pawn_promotion_is_legal() -> None:
    fen = "7k/P7/8/8/8/8/8/7K w - - 0 1"

    result = apply_uci_move(fen, "a7a8q")

    assert result.san == "a8=Q+"
    assert result.turn == "black"


def test_stalemate_is_detected_as_automatic_game_end() -> None:
    fen = "7k/5K2/6Q1/8/8/8/8/8 b - - 0 1"
    result = apply_uci_move(
        "7k/5K2/6Q1/8/8/8/8/8 w - - 0 1",
        "g6g7",
    )

    assert result.is_stalemate is True
    assert result.is_game_over is True
    assert result.outcome == {"termination": "stalemate", "winner": None}
