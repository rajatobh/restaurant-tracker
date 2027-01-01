# Restaurant Tracker

A personal app for logging the Sacramento-area restaurants I've visited, asking questions about them, and finding new places I'm likely to enjoy.

**Status:** in progress. See the roadmap below for what works today.

## What it will do

- **Track visits:** cuisine, mood, type, price, the good, the bad, and whether I'd go back
- **Answer questions** about my visits, citing my own notes, and say so when the notes don't contain the answer
- **Recommend new restaurants** by cuisine, mood and type, with a reason for each pick

## Design rules

- **SQL for facts, vector search for descriptions.** Price and cuisine have exact answers, so they are filtered with SQL. Mood and notes are free text, so they are searched by meaning.
- **No made-up restaurants.** The app only recommends places that exist in its database.
- **My opinions count.** Places I marked "won't go back" are never recommended, and places with similar problems rank lower.

## Stack

Python 3.13, SQLite, Chroma, Claude API, Streamlit, pytest

## Setup

You need Python 3.13. These commands are for macOS or Linux.

```bash
git clone https://github.com/rajatobh/restaurant-tracker.git
cd restaurant-tracker
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Start the app, which opens in your browser:

```bash
streamlit run app.py
```

Visits are saved in `data/restaurants.db`. To use a different file, set `DATABASE_PATH`.

Run the tests:

```bash
pytest
```

The app doesn't need an API key yet. When it does, copy `.env.example` to `.env` and add your key there.

## Roadmap

- [x] 1. Project setup
- [x] 2. Tracker: database and add/edit/list/delete functions
- [ ] 3. Streamlit UI
- [ ] 4. Semantic search over notes
- [ ] 5. Q&A with citations (RAG)
- [ ] 6. Import new restaurants
- [ ] 7. Recommendations
- [ ] 8. Evaluation
- [ ] 9. Docker and deployment

## How it's being built

I'm building this step by step with Claude Code as a coding partner. [JOURNEY.md](JOURNEY.md) records the decisions and what didn't work.
