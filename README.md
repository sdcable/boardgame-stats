# Board Game Stats

A personal board game statistics dashboard built with **Python**, **Pandas**, **Plotly**, and **Streamlit**—designed to be hosted for free on **Streamlit Community Cloud**.

## Project Structure

```text
boardgame-stats/
├── data/
│   ├── games.csv       # Your board game collection
│   ├── plays.csv       # One row per play session
│   └── scores.csv      # One row per player per play
├── src/
│   ├── loader.py       # Loads and cleans CSVs into DataFrames
│   ├── metrics.py      # Pure stats functions (H-index, win rates, summaries)
│   └── charts.py       # Reusable Plotly chart builders
├── tests/
│   └── test_metrics.py # Unit tests for metrics
├── app.py              # Streamlit dashboard UI
└── requirements.txt
```

## Run Locally

1. Create and activate a virtual environment:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
2. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```
3. Run the unit tests:
   ```powershell
   pytest
   ```
4. Launch the dashboard:
   ```powershell
   streamlit run app.py
   ```

## Deploy to Streamlit Community Cloud (Free)

1. Push this `boardgame-stats` folder to a **GitHub** repository.
2. Go to [share.streamlit.io](https://share.streamlit.io/) and sign in with GitHub.
3. Click **New app**, select your repository and branch, and set **Main file path** to `app.py`.
4. Click **Deploy**. Whenever you update the CSV files and push to GitHub, Streamlit Cloud automatically refreshes your live app.

## Updating Your Data

Replace the sample rows in `data/games.csv`, `data/plays.csv`, and `data/scores.csv` with your own plays. You can even edit CSVs directly in the GitHub web or mobile app.

## Fun Next Ideas to Learn

- Add a **head-to-head heatmap** in `src/charts.py`.
- Add a **`src/bgg_sync.py`** script to pull game weights, player counts, and box art from the BoardGameGeek XML API.
- Add a **"What Should We Play?"** tab that filters by player count, time limit, and weight.
- Connect **Google Sheets** as the live data source so you can log plays from your phone without editing CSVs.
