"""Pure statistical functions for board game play logs."""

from typing import Dict

import pandas as pd


def compute_h_index(play_counts: pd.Series) -> int:
    """Compute the board game H-index.

    H is the largest integer such that at least H games have been played >= H times.
    """
    if play_counts.empty:
        return 0
    counts = sorted((int(c) for c in play_counts.tolist() if c > 0), reverse=True)
    h = 0
    for idx, count in enumerate(counts, start=1):
        if count >= idx:
            h = idx
        else:
            break
    return h


def compute_summary(plays: pd.DataFrame, games: pd.DataFrame) -> Dict[str, float]:
    """Return high-level KPI metrics for the filtered plays."""
    if plays.empty:
        return {
            "total_plays": 0,
            "unique_games": 0,
            "total_hours": 0.0,
            "h_index": 0,
            "unplayed_games": len(games),
        }

    counts = plays["game_id"].value_counts()
    played_ids = set(plays["game_id"].dropna().unique())
    all_ids = set(games["game_id"].dropna().unique())

    return {
        "total_plays": int(len(plays)),
        "unique_games": int(len(played_ids)),
        "total_hours": round(float(plays["duration_mins"].sum()) / 60.0, 1),
        "h_index": compute_h_index(counts),
        "unplayed_games": int(len(all_ids - played_ids)),
    }


def player_leaderboard(plays: pd.DataFrame, scores: pd.DataFrame) -> pd.DataFrame:
    """Compute per-player plays, wins, win rate, and expected win rate."""
    if plays.empty or scores.empty:
        return pd.DataFrame(
            columns=["player", "plays", "wins", "win_rate", "expected_win_rate", "edge"]
        )

    valid_scores = scores[scores["play_id"].isin(plays["play_id"])].copy()
    if valid_scores.empty:
        return pd.DataFrame(
            columns=["player", "plays", "wins", "win_rate", "expected_win_rate", "edge"]
        )

    # Player count per play gives a fair baseline expected win rate (1 / N).
    player_counts = valid_scores.groupby("play_id")["player"].count().rename("num_players")
    valid_scores = valid_scores.join(player_counts, on="play_id")
    valid_scores["expected_win"] = 1.0 / valid_scores["num_players"]

    board = (
        valid_scores.groupby("player", as_index=False)
        .agg(
            plays=("play_id", "count"),
            wins=("is_winner", "sum"),
            expected_wins=("expected_win", "sum"),
        )
    )
    board["win_rate"] = (board["wins"] / board["plays"] * 100).round(1)
    board["expected_win_rate"] = (board["expected_wins"] / board["plays"] * 100).round(1)
    board["edge"] = (board["win_rate"] - board["expected_win_rate"]).round(1)
    board = board.drop(columns=["expected_wins"]).sort_values(
        by=["win_rate", "wins", "plays"], ascending=[False, False, False]
    )
    return board.reset_index(drop=True)


def game_stats(plays: pd.DataFrame, scores: pd.DataFrame) -> pd.DataFrame:
    """Summarize plays, total time, average duration, and top score per game."""
    if plays.empty:
        return pd.DataFrame(
            columns=["game_name", "category", "weight", "plays", "total_hours", "avg_mins"]
        )

    summary = (
        plays.groupby(["game_id", "game_name", "category", "weight"], as_index=False)
        .agg(
            plays=("play_id", "count"),
            total_mins=("duration_mins", "sum"),
            avg_mins=("duration_mins", "mean"),
        )
    )
    summary["total_hours"] = (summary["total_mins"] / 60.0).round(1)
    summary["avg_mins"] = summary["avg_mins"].round(0).astype(int)

    valid_scores = scores[scores["play_id"].isin(plays["play_id"])]
    if not valid_scores.empty:
        high_scores = (
            valid_scores.merge(plays[["play_id", "game_id"]], on="play_id", how="inner")
            .groupby("game_id")["score"]
            .max()
            .rename("high_score")
        )
        summary = summary.merge(high_scores, on="game_id", how="left")

    return (
        summary.drop(columns=["game_id", "total_mins"])
        .sort_values(by=["plays", "total_hours"], ascending=[False, False])
        .reset_index(drop=True)
    )


def plays_over_time(plays: pd.DataFrame) -> pd.DataFrame:
    """Aggregate play count and hours played by calendar month."""
    if plays.empty:
        return pd.DataFrame(columns=["month", "plays", "hours"])

    monthly = plays.copy()
    monthly["month"] = monthly["date"].dt.to_period("M").astype(str)
    grouped = (
        monthly.groupby("month", as_index=False)
        .agg(plays=("play_id", "count"), mins=("duration_mins", "sum"))
        .sort_values("month")
    )
    grouped["hours"] = (grouped["mins"] / 60.0).round(1)
    return grouped.drop(columns=["mins"]).reset_index(drop=True)
