# Journey

What we tried, what failed, and why we chose each approach.

## Step 1: Setup

**Ignore rules before anything else.** Git keeps history, so a key committed once stays there even after the file is deleted. `.gitignore` was the first commit, before any secrets or personal data existed.

**Python 3.13 over 3.14.** We installed Chroma, Streamlit, the Claude SDK and pytest on both versions and ran a small Chroma query on each. Both worked, but 3.14 showed a deprecation warning from inside Chroma, so we picked the quieter one.

**What failed:** the first Chroma test crashed on both versions. The cause was our test, not Python: Chroma collection names need at least 3 characters and we had used `"t"`. Reading the full error avoided blaming the wrong thing.

**Dependencies arrive when they're used.** Streamlit, Chroma and the Claude SDK get added in the steps that need them, so each one has a clear reason in the git history.

**App logic separate from the UI.** Code lives in the `restaurant_tracker` package, and Streamlit will only call into it. That way the logic can be tested without opening a browser.

**One line of pytest config.** Running plain `pytest` couldn't find our package, because it doesn't add the project root to Python's import path. Setting `pythonpath = ["."]` in `pyproject.toml` fixes that.

## Step 2: Tracker

**Two tables instead of one.** `restaurants` holds facts about a place and `visits` will hold what I thought of it. With one table, visiting a place three times would store its cuisine three times, and the copies could drift apart. It also means restaurants imported later are simply ones with no visits yet.

**The database checks the data too.** Rules like "price is 1 to 4" live in the table itself, so bad data is rejected whichever part of the app sends it.

**Link checking is off by default in SQLite.** In a quick test it accepted a visit to a restaurant that didn't exist. `connect()` turns the check on every time, and a test makes sure it stays on.

**"Would go back" has three answers: definitely, yes or no.** "No" gives a clear rule for never recommending a place, and "definitely" is a stronger signal for ranking by taste. It's stored on each visit, so the latest visit can decide if my opinion changes.

**Dates are stored as text like `2026-12-01`.** SQLite has no date type. This format sorts correctly as plain text, and the table rejects impossible dates such as February 30.

**Plain functions and plain SQL.** Each function takes the database connection as its first argument, so tests can pass in a temporary one. We skipped an ORM (a library that writes SQL for you) because two tables don't need it, and the SQL stays easy to read and explain.

**Deleting a restaurant with visits is refused.** SQLite could delete the visits along with it (`ON DELETE CASCADE`), but one wrong click would then wipe out my notes. Deleting the visits first makes it a deliberate choice.

**Editing needs every field.** If the fields were optional, forgetting one would silently blank it. The edit form will have all the values anyway.

**Visits are read with a JOIN.** Restaurant details are stored once and attached when visits are read. Renaming a restaurant therefore updates every past visit, which a test confirms.

**Deleting a visit keeps the restaurant.** The facts about a place are still true without the visit. The catch: a restaurant added by mistake has to be deleted separately, or it could later look like somewhere new to recommend.

## Step 3: Streamlit UI

**Pages only show things.** They call the tracker functions and contain no SQL, so the logic stays testable without a UI.

**A new database connection each time a page runs.** Streamlit reruns the whole page on every click, possibly in a different thread, and SQLite connections are tied to the thread that opened them. Opening a local file is fast, so we open and close one each time instead of sharing it.

**Private by default.** Streamlit's default settings made the app reachable from other devices on the network and sent usage statistics. `.streamlit/config.toml` turns both off.

**Notes are shown exactly as typed.** Streamlit reads `$...$` as a math formula, so "$5 or $6" could come out garbled. Notes are shown as plain text, and names and details have their special characters escaped.

**Cuisine and type are dropdowns that accept new entries.** A fixed list would always be missing something, and a plain text box would collect "Thai", "thai" and "THAI". The form also reuses a saved spelling when only the capital letters differ. It can't tell that "Thai food" means "Thai", so that part is up to me.

**The form empties after a save but not after a mistake.** Streamlit's `clear_on_submit` option clears it either way, which would throw away everything typed when only the name was missing. We give the form a new key after each save instead.

**Every restaurant in the visit dropdown has a unique label.** Streamlit identifies a choice by its label, so two places with the same name and details could save a visit to the wrong one. Matching labels get the restaurant's id added.

**"Would you go back?" starts empty.** A preselected answer is easy to save by accident, and this one decides what gets recommended.
