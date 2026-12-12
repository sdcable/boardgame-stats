"""Reusable Plotly chart builders for the board game stats dashboard."""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


def plays_per_month_chart(monthly_df: pd.DataFrame) -> go.Figure:
    """Bar chart of play sessions per month."""
    fig = px.bar(
        monthly_df,
        x="month",
        y="plays",
        text="plays",
        hover_data={"hours": True},
        labels={"month": "Month", "plays": "Plays", "hours": "Hours"},
        title="Plays per Month",
    )
    fig.update_traces(textposition="outside")
    fig.update_layout(yaxis_dtick=1, margin=dict(t=50, l=20, r=20, b=20))
    return fig


def most_played_games_chart(games_df: pd.DataFrame) -> go.Figure:
    """Horizontal bar chart of most played games."""
    top = games_df.sort_values("plays", ascending=True)
    fig = px.bar(
        top,
        x="plays",
        y="game_name",
        orientation="h",
        color="category",
        text="plays",
        hover_data={"total_hours": True, "avg_mins": True, "weight": True},
        labels={
            "plays": "Plays",
            "game_name": "Game",
            "category": "Category",
            "total_hours": "Hours",
            "avg_mins": "Avg Mins",
            "weight": "Weight",
        },
        title="Most Played Games",
    )
    fig.update_traces(textposition="outside")
    fig.update_layout(xaxis_dtick=1, margin=dict(t=50, l=20, r=20, b=20))
    return fig


def player_win_rate_chart(leaderboard_df: pd.DataFrame) -> go.Figure:
    """Grouped bar chart comparing actual vs. expected win rate per player."""
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            name="Actual Win Rate (%)",
            x=leaderboard_df["player"],
            y=leaderboard_df["win_rate"],
            text=leaderboard_df["win_rate"].apply(lambda v: f"{v:.1f}%"),
            textposition="outside",
        )
    )
    fig.add_trace(
        go.Bar(
            name="Expected Win Rate (%)",
            x=leaderboard_df["player"],
            y=leaderboard_df["expected_win_rate"],
            text=leaderboard_df["expected_win_rate"].apply(lambda v: f"{v:.1f}%"),
            textposition="outside",
        )
    )
    fig.update_layout(
        barmode="group",
        title="Win Rate vs. Expected (Adjusted for Player Count)",
        yaxis_title="Win Rate (%)",
        yaxis_range=[0, max(100.0, float(leaderboard_df["win_rate"].max()) + 15)],
        margin=dict(t=50, l=20, r=20, b=20),
    )
    return fig
