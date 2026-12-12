"""Unit tests for core board game stats metrics."""

import pandas as pd

from src.metrics import compute_h_index, compute_summary, player_leaderboard


def test_h_index_standard():
    counts = pd.Series([5, 4, 3, 2, 1])
    assert compute_h_index(counts) == 3


def test_h_index_empty():
    assert compute_h_index(pd.Series([], dtype=int)) == 0


def test_h_index_ignores_zero_plays():
    counts = pd.Series([2, 2, 0, 0])
    assert compute_h_index(counts) == 2


def test_compute_summary():
    games = pd.DataFrame({"game_id": ["a", "b", "c"]})
    plays = pd.DataFrame(
        {
            "play_id": [1, 2, 3],
            "game_id": ["a", "a", "b"],
            "duration_mins": [60, 30, 90],
        }
    )
    summary = compute_summary(plays, games)
    assert summary["total_plays"] == 3
    assert summary["unique_games"] == 2
    assert summary["total_hours"] == 3.0
    assert summary["h_index"] == 1
    assert summary["unplayed_games"] == 1


def test_player_leaderboard_expected_win_rate():
    plays = pd.DataFrame({"play_id": [1, 2]})
    scores = pd.DataFrame(
        {
            "play_id": [1, 1, 2, 2, 2, 2],
            "player": ["Alex", "Jordan", "Alex", "Jordan", "Sam", "Taylor"],
            "is_winner": [True, False, False, True, False, False],
        }
    )
    board = player_leaderboard(plays, scores).set_index("player")
    # Alex played a 2-player (0.5 expected) and 4-player (0.25 expected) -> 37.5%
    assert board.loc["Alex", "expected_win_rate"] == 37.5
    assert board.loc["Alex", "win_rate"] == 50.0
    assert board.loc["Alex", "edge"] == 12.5
