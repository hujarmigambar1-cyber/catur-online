import pytest

from app.game_service import (
    GameAccessError,
    GameConflictError,
    GameFinishedError,
    GameNotFoundError,
    GameService,
)


@pytest.fixture
def service() -> GameService:
    return GameService()


def create_game(service: GameService) -> dict:
    return service.create_game("white-player", "black-player")


def test_create_game_starts_at_initial_position(service: GameService) -> None:
    game = create_game(service)

    assert game["status"] == "active"
    assert game["side_to_move"] == "white"
    assert game["version"] == 0
    assert game["moves"] == []
    assert game["white_player_id"] == "white-player"


def test_same_player_cannot_be_both_sides(service: GameService) -> None:
    with pytest.raises(GameConflictError):
        service.create_game("same", "same")


def test_only_player_whose_turn_it_is_can_move(service: GameService) -> None:
    game = create_game(service)

    with pytest.raises(GameAccessError):
        service.apply_move(game["id"], "black-player", "e7e5", 0, "move-1")


def test_move_updates_fen_ply_and_version(service: GameService) -> None:
    game = create_game(service)

    response = service.apply_move(game["id"], "white-player", "e2e4", 0, "move-1")

    assert response["duplicate"] is False
    assert response["move"]["ply"] == 1
    assert response["move"]["version"] == 1
    assert response["move"]["san"] == "e4"
    assert response["game"]["side_to_move"] == "black"
    assert response["game"]["version"] == 1


def test_stale_version_is_rejected(service: GameService) -> None:
    game = create_game(service)
    service.apply_move(game["id"], "white-player", "e2e4", 0, "move-1")

    with pytest.raises(GameConflictError, match="stale"):
        service.apply_move(game["id"], "black-player", "e7e5", 0, "move-2")


def test_duplicate_move_is_idempotent(service: GameService) -> None:
    game = create_game(service)
    first = service.apply_move(game["id"], "white-player", "e2e4", 0, "move-1")
    retry = service.apply_move(game["id"], "white-player", "e2e4", 0, "move-1")

    assert first["duplicate"] is False
    assert retry["duplicate"] is True
    assert retry["move"] == first["move"]
    assert retry["game"]["version"] == 1
    assert len(retry["game"]["moves"]) == 1


def test_reusing_idempotency_key_for_different_move_is_rejected(service: GameService) -> None:
    game = create_game(service)
    service.apply_move(game["id"], "white-player", "e2e4", 0, "move-1")

    with pytest.raises(GameConflictError, match="already used"):
        service.apply_move(game["id"], "white-player", "d2d4", 0, "move-1")


def test_illegal_move_does_not_change_game(service: GameService) -> None:
    game = create_game(service)

    with pytest.raises(ValueError):
        service.apply_move(game["id"], "white-player", "e2e5", 0, "move-1")

    unchanged = service.get_game(game["id"])
    assert unchanged["version"] == 0
    assert unchanged["moves"] == []


def test_checkmate_finishes_game_once(service: GameService) -> None:
    game = create_game(service)
    moves = [
        ("white-player", "f2f3"),
        ("black-player", "e7e5"),
        ("white-player", "g2g4"),
        ("black-player", "d8h4"),
    ]
    version = 0
    for index, (player, uci) in enumerate(moves, start=1):
        response = service.apply_move(game["id"], player, uci, version, f"move-{index}")
        version += 1

    finished = response["game"]
    assert finished["status"] == "finished"
    assert finished["result"] == "black_win"
    assert finished["termination"] == "checkmate"
    assert finished["version"] == 4
    with pytest.raises(GameFinishedError):
        service.apply_move(game["id"], "white-player", "e2e4", 4, "move-after-end")


def test_unknown_game_is_not_found(service: GameService) -> None:
    with pytest.raises(GameNotFoundError):
        service.get_game("00000000-0000-0000-0000-000000000000")
