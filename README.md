# My Tasks

A simple Streamlit to-do list for adding, completing, and removing tasks.

## Run locally

Create `.streamlit/secrets.toml` with your chosen shared password:

```toml
app_password = "choose-a-long-unique-password"
```

This file is ignored by Git; do not commit your password.

```bash
python -m pip install -r requirements.txt
streamlit run app.py
```

## Deploy on Streamlit Community Cloud

1. Push this repository to GitHub.
2. In Streamlit Community Cloud, create an app from this repository.
3. Set the main file path to `app.py` and deploy.
4. Open the app's **Settings → Secrets**, add `app_password = "your-long-unique-password"`, and save.

The shared password gates access to the app; anyone who has it can use the list. Tasks are stored in Streamlit session state, so they are temporary and are not shared across sessions. Use persistent storage if you need tasks to survive sessions.