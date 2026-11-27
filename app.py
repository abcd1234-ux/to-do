import hmac
import html
from datetime import date
from uuid import uuid4

import streamlit as st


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
    app_password = st.secrets["app_password"]
except (FileNotFoundError, KeyError):
    st.error("Login is not configured. Add `app_password` to Streamlit secrets to enable access.")
    st.stop()

if not isinstance(app_password, str) or not app_password:
    st.error("The `app_password` Streamlit secret must be a non-empty string.")
    st.stop()

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if not st.session_state.authenticated:
    st.markdown(
        '<div class="login-card"><div class="eyebrow">MY TASKS</div>'
        '<h1>Welcome back.</h1><p class="login-copy">Enter the shared password to open your list.</p></div>',
        unsafe_allow_html=True,
    )
    with st.form("login-form"):
        password = st.text_input("Shared password", type="password")
        login_submitted = st.form_submit_button("Log in", width="stretch")

    if login_submitted:
        if hmac.compare_digest(password.encode("utf-8"), app_password.encode("utf-8")):
            st.session_state.authenticated = True
            st.rerun()
        else:
            st.error("That password is not correct.")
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
        st.session_state.authenticated = False
        st.rerun()
st.markdown('<div class="section-rule"></div>', unsafe_allow_html=True)

st.markdown('<div class="eyebrow">A clear list for today</div>', unsafe_allow_html=True)
st.markdown('<div class="hero-title">Do the next<br><span>small thing.</span></div>', unsafe_allow_html=True)

if "tasks" not in st.session_state:
    st.session_state.tasks = [
        {"id": "starter-1", "text": "Reply to overdue email", "done": False},
        {"id": "starter-2", "text": "Take a walk after lunch", "done": False},
        {"id": "starter-3", "text": "Plan tomorrow's priorities", "done": True},
    ]

with st.form("add-task", clear_on_submit=True):
    input_column, button_column = st.columns([5, 1], gap="small")
    with input_column:
        new_task = st.text_input(
            "New task",
            label_visibility="collapsed",
            placeholder="What needs to get done?",
        )
    with button_column:
        add_task = st.form_submit_button("Add task", width="stretch")

if add_task:
    cleaned_task = new_task.strip()
    if cleaned_task:
        st.session_state.tasks.insert(
            0,
            {"id": uuid4().hex, "text": cleaned_task, "done": False},
        )
        st.rerun()

tasks = st.session_state.tasks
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
            st.session_state.tasks = [
                item for item in st.session_state.tasks if item["id"] != task["id"]
            ]
            st.rerun()

    if checked != task["done"]:
        task["done"] = checked
