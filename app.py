import html
import sqlite3
from datetime import date

import streamlit as st
from task_database import (
    DATABASE_PATH,
    add_task as add_task_entry,
    authenticate_user,
    create_account,
    delete_task,
    get_tasks,
    initialize_database,
    set_task_completed,
)


st.set_page_config(page_title="My Tasks", page_icon="✓", layout="wide")

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Fraunces:opsz,wght@9..144,500;9..144,600&display=swap');

    :root {
        --paper: #f5f4ed;
        --ink: #252923;
        --muted: #7b8075;
        --line: #ddded4;
        --green: #3f644c;
        --cream: #fffefa;
        --lime: #ddecac;
    }

    .stApp { background: var(--paper); color: var(--ink); }
    .block-container { max-width: 960px; padding-top: 2.25rem; padding-bottom: 4rem; }
    h1, h2, h3, p, label, button { font-family: "DM Sans", sans-serif; }

    .topbar {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 48px;
        padding-bottom: 18px;
        border-bottom: 1px solid var(--line);
    }
    .brand { display: flex; align-items: center; gap: 9px; font-size: 13px; font-weight: 700; }
    .brand-mark {
        display: grid;
        width: 30px;
        height: 30px;
        place-items: center;
        border-radius: 50%;
        background: var(--lime);
        color: var(--green);
        font-size: 17px;
    }
    .date-label { color: var(--muted); font-size: 12px; }
    .eyebrow {
        color: var(--muted);
        font-size: 11px;
        font-weight: 700;
        letter-spacing: .1em;
        text-transform: uppercase;
    }
    .hero-title {
        margin: 12px 0 32px;
        color: var(--ink);
        font: 500 clamp(44px, 7vw, 76px)/.95 "Fraunces", Georgia, serif;
    }
    .hero-title span { color: var(--green); }

    div[data-testid="stForm"] {
        padding: 0;
        border: 0;
        background: transparent;
    }
    .stTextInput input {
        height: 54px;
        border: 1px solid var(--line);
        border-radius: 4px;
        background: var(--cream);
        color: var(--ink);
    }
    .stTextInput input:focus {
        border-color: var(--green);
        box-shadow: 0 0 0 2px #dfe8d7;
    }
    .stFormSubmitButton > button {
        height: 54px;
        border: 0;
        border-radius: 4px;
        background: var(--green);
        color: white;
        font-weight: 700;
    }
    .stFormSubmitButton > button:hover { background: #2f503a; color: white; }
    .section-rule { border-top: 1px solid var(--line); margin: 18px 0 26px; }
    .login-card {
        max-width: 460px;
        margin: 3rem auto;
        padding: 28px;
        border: 1px solid var(--line);
        border-radius: 4px;
        background: var(--cream);
    }
    .login-card h1 {
        margin: 10px 0 8px;
        font: 500 36px "Fraunces", Georgia, serif;
    }
    .login-copy { margin-bottom: 22px; color: var(--muted); font-size: 14px; }

    .task-summary {
        display: flex;
        justify-content: space-between;
        margin: 38px 0 8px;
        padding-bottom: 14px;
        border-bottom: 1px solid var(--line);
        color: var(--muted);
        font-size: 12px;
        font-weight: 700;
    }
    .task-row {
        display: grid;
        grid-template-columns: 28px minmax(0, 1fr) auto;
        align-items: center;
        gap: 10px;
        min-height: 68px;
        border-bottom: 1px solid var(--line);
    }
    .task-name {
        color: var(--ink);
        font-size: 15px;
        line-height: 1.45;
        overflow-wrap: anywhere;
    }
    .task-name.done { color: var(--muted); text-decoration: line-through; }
    .stCheckbox label > span { color: var(--ink); }
    div[data-testid="stButton"] > button {
        border: 0;
        background: transparent;
        color: var(--muted);
        font-size: 12px;
    }
    div[data-testid="stButton"] > button:hover {
        border: 0;
        background: transparent;
        color: #a34431;
    }
    .empty-state { padding: 28px 0; color: var(--muted); font-size: 14px; }

    @media (max-width: 700px) {
        .block-container { padding: 1.25rem 1rem 3rem; }
        .topbar { margin-bottom: 34px; }
        .hero-title { margin-bottom: 24px; }
        .date-label { display: none; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

try:
    initialize_database()
except sqlite3.Error as error:
    st.error(f"Could not initialize the local database at {DATABASE_PATH}: {error}")
    st.stop()

if "user_id" not in st.session_state:
    st.markdown(
        '<div class="login-card"><div class="eyebrow">MY TASKS</div>'
        '<h1>Your own little list.</h1>'
        '<p class="login-copy">Log in or create an account to save your own tasks.</p></div>',
        unsafe_allow_html=True,
    )
    login_tab, signup_tab = st.tabs(["Log in", "Create account"])

    with login_tab:
        with st.form("login-form", clear_on_submit=True):
            login_email = st.text_input("Email", key="login-email")
            login_password = st.text_input("Password", type="password", key="login-password")
            login_submitted = st.form_submit_button("Log in", width="stretch")

        if login_submitted:
            try:
                user = authenticate_user(login_email, login_password)
            except sqlite3.Error as error:
                st.error(f"Could not log in: {error}")
            else:
                if user:
                    st.session_state["user_id"] = user["id"]
                    st.session_state["user_email"] = user["email"]
                    st.rerun()
                st.error("Email or password is incorrect.")

    with signup_tab:
        with st.form("signup-form", clear_on_submit=True):
            signup_email = st.text_input("Email", key="signup-email")
            signup_password = st.text_input("Password", type="password", key="signup-password")
            confirm_password = st.text_input(
                "Confirm password",
                type="password",
                key="signup-confirm-password",
            )
            signup_submitted = st.form_submit_button("Create account", width="stretch")

        if signup_submitted:
            normalized_email = signup_email.strip().lower()
            if not normalized_email:
                st.error("Enter your email address.")
            elif "@" not in normalized_email:
                st.error("Enter a valid email address.")
            elif len(signup_password) < 8:
                st.error("Choose a password with at least 8 characters.")
            elif signup_password != confirm_password:
                st.error("The passwords do not match.")
            else:
                try:
                    user_id = create_account(normalized_email, signup_password)
                except sqlite3.Error as error:
                    st.error(f"Could not create account: {error}")
                else:
                    if user_id is not None:
                        st.session_state["user_id"] = user_id
                        st.session_state["user_email"] = normalized_email
                        st.rerun()
                    st.error("An account with that email already exists.")
    st.stop()

today = date.today()
brand_column, date_column, logout_column = st.columns([3, 2, 1], vertical_alignment="center")
with brand_column:
    st.markdown(
        '<div class="brand"><span class="brand-mark">✓</span> MY TASKS</div>',
        unsafe_allow_html=True,
    )
with date_column:
    st.markdown(
        f'<div class="date-label">{today.strftime("%A, %B %-d")}</div>',
        unsafe_allow_html=True,
    )
with logout_column:
    if st.button("Log out", width="stretch"):
        st.session_state.pop("user_id", None)
        st.session_state.pop("user_email", None)
        st.rerun()
st.markdown('<div class="section-rule"></div>', unsafe_allow_html=True)

st.markdown('<div class="eyebrow">A clear list for today</div>', unsafe_allow_html=True)
st.markdown('<div class="hero-title">Do the next<br><span>small thing.</span></div>', unsafe_allow_html=True)
st.caption(f"Signed in as {st.session_state.get('user_email', '')}")

with st.form("add-task", clear_on_submit=True):
    input_column, button_column = st.columns([5, 1], gap="small")
    with input_column:
        new_task = st.text_input(
            "New task",
            label_visibility="collapsed",
            placeholder="What needs to get done?",
            max_chars=200,
        )
    with button_column:
        add_task = st.form_submit_button("Add task", width="stretch")

if add_task:
    cleaned_task = new_task.strip()
    if cleaned_task:
        try:
            add_task_entry(
                st.session_state["user_id"],
                cleaned_task,
            )
        except sqlite3.Error as error:
            st.error(f"Could not add task: {error}")
        else:
            st.rerun()

try:
    tasks = get_tasks(st.session_state["user_id"])
except sqlite3.Error as error:
    st.error(f"Could not load tasks: {error}")
    st.stop()

open_count = sum(not task["done"] for task in tasks)
done_count = len(tasks) - open_count
st.markdown(
    f'<div class="task-summary"><span>TODAY</span>'
    f'<span>{open_count} left · {done_count} done</span></div>',
    unsafe_allow_html=True,
)

if not tasks:
    st.markdown('<div class="empty-state">Nothing on the list. Add one small task above.</div>', unsafe_allow_html=True)

for task in tasks:
    checkbox_column, text_column, delete_column = st.columns([0.06, 0.84, 0.10], gap="small")
    with checkbox_column:
        checked = st.checkbox(
            "Complete",
            value=task["done"],
            key=f"task-{task['id']}",
            label_visibility="collapsed",
        )
    with text_column:
        text_class = "task-name done" if checked else "task-name"
        safe_text = html.escape(task["text"])
        st.markdown(f'<div class="{text_class}">{safe_text}</div>', unsafe_allow_html=True)
    with delete_column:
        if st.button("Remove", key=f"remove-{task['id']}"):
            try:
                deleted = delete_task(st.session_state["user_id"], task["id"])
            except sqlite3.Error as error:
                st.error(f"Could not remove task: {error}")
            else:
                if deleted:
                    st.rerun()

    if checked != task["done"]:
        try:
            updated = set_task_completed(st.session_state["user_id"], task["id"], checked)
        except sqlite3.Error as error:
            st.error(f"Could not update task: {error}")
        else:
            if updated:
                st.rerun()
