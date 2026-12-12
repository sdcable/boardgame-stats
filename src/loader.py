"""Load and validate board game CSV data into pandas DataFrames."""

from pathlib import Path
from typing import Tuple

import pandas as pd

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def _parse_bool(series: pd.Series) -> pd.Series:
    """Convert common truthy string/boolean values to bool."""
    return (
        series.astype(str)
        .str.strip()
        .str.lower()
        .isin({"true", "1", "yes", "y"})
    )


def load_data(
    data_dir: Path = DATA_DIR,
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Load games, plays, and scores CSV files.

    Returns:
        (games, plays, scores) DataFrames with parsed types.
    """
    games = pd.read_csv(data_dir / "games.csv")
    plays = pd.read_csv(data_dir / "plays.csv")
    scores = pd.read_csv(data_dir / "scores.csv")

    plays["date"] = pd.to_datetime(plays["date"])
    plays["duration_mins"] = pd.to_numeric(plays["duration_mins"], errors="coerce").fillna(0)
    scores["score"] = pd.to_numeric(scores["score"], errors="coerce")
    scores["is_winner"] = _parse_bool(scores["is_winner"])

    # Enrich plays with game metadata for convenient filtering and display.
    plays = plays.merge(
        games[["game_id", "name", "weight", "category", "min_players", "max_players"]],
        on="game_id",
        how="left",
    ).rename(columns={"name": "game_name"})

    return games, plays, scores
