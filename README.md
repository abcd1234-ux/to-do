# My Tasks

A simple Streamlit to-do list with separate email/password accounts. Each person sees only their own tasks. Accounts and tasks are stored in a local SQLite database (`tasks.db`).

## Run locally

```bash
python -m pip install -r requirements.txt
streamlit run app.py
```

No external database, API keys, or secrets are needed. The first run creates `tasks.db` beside the app. Passwords are stored as salted PBKDF2 hashes, not plain text. The database is excluded from Git.

## Deploy on Streamlit Community Cloud

1. Push the repository to GitHub.
2. In Streamlit Community Cloud, create an app from the repository, select branch `main`, and set the main file to `app.py`.
3. Deploy. The app creates its SQLite database automatically; no secrets or external services need configuring.

**Important:** SQLite on Streamlit Community Cloud uses the app's local filesystem, which is not durable storage. Accounts and tasks may be lost when the app restarts, rebuilds, or moves to another instance. This setup is convenient for trying the app, but it is not suitable for reliable hosted storage. For durable multi-user accounts on Streamlit Cloud, use an external database or a host that provides a persistent disk.

The SQLite database is local to each running copy of the app. It is not shared or synchronized between a local computer and Streamlit Cloud.
