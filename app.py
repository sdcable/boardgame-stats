"""Streamlit dashboard for personal board game statistics."""

import streamlit as st

from src.charts import (
    most_played_games_chart,
    player_win_rate_chart,
    plays_per_month_chart,
)
from src.loader import load_data
from src.metrics import (
    compute_summary,
    game_stats,
    player_leaderboard,
    plays_over_time,
)

st.set_page_config(
    page_title="Board Game Stats",
    page_icon="🎲",
    layout="wide",
)


@st.cache_data
def get_data():
    return load_data()


games, plays, scores = get_data()

st.title("🎲 Board Game Stats")
st.caption("Personal play log, win rates, and collection insights.")

# --- Sidebar filters ---
st.sidebar.header("Filters")

min_date = plays["date"].min().date()
max_date = plays["date"].max().date()
date_range = st.sidebar.date_input(
    "Date range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
)

all_categories = sorted(games["category"].dropna().unique().tolist())
selected_categories = st.sidebar.multiselect(
    "Categories",
    options=all_categories,
    default=all_categories,
)

all_players = sorted(scores["player"].dropna().unique().tolist())
selected_players = st.sidebar.multiselect(
    "Include plays with player(s)",
    options=all_players,
    default=[],
    help="Leave empty to include all plays.",
)

# Apply filters
filtered_plays = plays.copy()
if isinstance(date_range, tuple) and len(date_range) == 2:
    start_date, end_date = date_range
    filtered_plays = filtered_plays[
        (filtered_plays["date"].dt.date >= start_date)
        & (filtered_plays["date"].dt.date <= end_date)
    ]

if selected_categories:
    filtered_plays = filtered_plays[filtered_plays["category"].isin(selected_categories)]
else:
    filtered_plays = filtered_plays.iloc[0:0]

if selected_players:
    matching_play_ids = scores[scores["player"].isin(selected_players)]["play_id"].unique()
    filtered_plays = filtered_plays[filtered_plays["play_id"].isin(matching_play_ids)]

# --- Top-level KPIs ---
summary = compute_summary(filtered_plays, games)
k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Total Plays", summary["total_plays"])
k2.metric("Unique Games", summary["unique_games"])
k3.metric("Hours Played", f"{summary['total_hours']:.1f}")
k4.metric("H-Index", summary["h_index"])
k5.metric("Unplayed in Collection", summary["unplayed_games"])

if filtered_plays.empty:
    st.info("No plays match your current filters. Adjust the sidebar filters to see stats.")
    st.stop()

monthly_df = plays_over_time(filtered_plays)
games_df = game_stats(filtered_plays, scores)
leaderboard_df = player_leaderboard(filtered_plays, scores)

# --- Main Tabs ---
tab_overview, tab_players, tab_games, tab_log = st.tabs(
    ["Overview", "Players", "Games", "Play Log"]
)

with tab_overview:
    col_left, col_right = st.columns(2)
    with col_left:
        st.plotly_chart(plays_per_month_chart(monthly_df), use_container_width=True)
    with col_right:
        st.plotly_chart(most_played_games_chart(games_df), use_container_width=True)

with tab_players:
    st.plotly_chart(player_win_rate_chart(leaderboard_df), use_container_width=True)
    st.subheader("Player Leaderboard")
    st.dataframe(
        leaderboard_df.rename(
            columns={
                "player": "Player",
                "plays": "Plays",
                "wins": "Wins",
                "win_rate": "Win Rate (%)",
                "expected_win_rate": "Expected (%)",
                "edge": "Edge (+/- %)",
            }
        ),
        use_container_width=True,
        hide_index=True,
    )

with tab_games:
    st.subheader("Game Summary")
    st.dataframe(
        games_df.rename(
            columns={
                "game_name": "Game",
                "category": "Category",
                "weight": "Weight",
                "plays": "Plays",
                "total_hours": "Total Hours",
                "avg_mins": "Avg Mins",
                "high_score": "High Score",
            }
        ),
        use_container_width=True,
        hide_index=True,
    )

    played_ids = set(filtered_plays["game_id"].unique())
    shelf_of_shame = games[~games["game_id"].isin(played_ids)][
        ["name", "category", "min_players", "max_players", "weight"]
    ]
    st.subheader("Shelf of Shame (Unplayed in Current Filter)")
    if shelf_of_shame.empty:
        st.success("Every game in your collection has been played!")
    else:
        st.dataframe(
            shelf_of_shame.rename(
                columns={
                    "name": "Game",
                    "category": "Category",
                    "min_players": "Min Players",
                    "max_players": "Max Players",
                    "weight": "Weight",
                }
            ),
            use_container_width=True,
            hide_index=True,
        )

with tab_log:
    st.subheader("Recent Play Log")
    winners = (
        scores[scores["is_winner"]]
        .groupby("play_id")["player"]
        .apply(lambda names: ", ".join(sorted(names)))
        .rename("winners")
    )
    log_df = (
        filtered_plays.merge(winners, on="play_id", how="left")
        .sort_values("date", ascending=False)[
            ["date", "game_name", "duration_mins", "winners", "location", "notes"]
        ]
        .copy()
    )
    log_df["date"] = log_df["date"].dt.strftime("%Y-%m-%d")
    st.dataframe(
        log_df.rename(
            columns={
                "date": "Date",
                "game_name": "Game",
                "duration_mins": "Minutes",
                "winners": "Winner(s)",
                "location": "Location",
                "notes": "Notes",
            }
        ),
        use_container_width=True,
        hide_index=True,
    )
