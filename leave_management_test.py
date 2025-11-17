"""
Leave Management System — Modern UI + Theme Toggle (No Sidebar)
Requirements: streamlit, pandas
Run:
    pip install streamlit pandas
    streamlit run leave_management_streamlit.py
"""

import streamlit as st
import pandas as pd
import os
import hashlib
from datetime import datetime, date

st.set_page_config(page_title="Leave Management System", layout="centered")
# Disable Streamlit internal UI warnings
st.set_option("client.showErrorDetails", False)
st.set_option("client.showSidebarNavigation", False)

# ---------- CONFIG ----------
USERS_CSV = "users_db.csv"
REQS_CSV = "requests_db.csv"
ADMIN_PASSWORD = "admin1234"

def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()


# ---------- INITIALIZE DATABASES ----------
def init_dbs():
    admin_record = pd.DataFrame([
        {"username": "admin", "password_hash": hash_password(ADMIN_PASSWORD), "role": "admin"}
    ])

    # Users DB
    if os.path.exists(USERS_CSV):
        users = pd.read_csv(USERS_CSV)
        users = users[users.username != "admin"]  # remove old admin row
        users = pd.concat([users, admin_record], ignore_index=True)
    else:
        users = admin_record
    users.to_csv(USERS_CSV, index=False)

    # Requests DB
    if not os.path.exists(REQS_CSV):
        cols = [
            "id", "username", "applicant_name",
            "reason", "start_date", "end_date",
            "status", "admin", "timestamp"
        ]
        pd.DataFrame(columns=cols).to_csv(REQS_CSV, index=False)

init_dbs()


# ---------- DATA HELPERS ----------
@st.cache_data(ttl=30)
def load_users():
    return pd.read_csv(USERS_CSV)

@st.cache_data(ttl=30)
def load_requests():
    return pd.read_csv(REQS_CSV)

def save_users(df: pd.DataFrame):
    df.to_csv(USERS_CSV, index=False)
    load_users.clear()

def save_requests(df: pd.DataFrame):
    df.to_csv(REQS_CSV, index=False)
    load_requests.clear()


# ---------- SESSION ----------
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.username = None
    st.session_state.role = None

if "page" not in st.session_state:
    st.session_state.page = "Home"

if "theme" not in st.session_state:
    st.session_state.theme = "dark"


# ---------- THEME & GLOBAL CSS ----------
def apply_theme():
    
    dark = st.session_state.theme == "dark"

    # Theme-specific colors
    app_bg = (
        "radial-gradient(circle at top, #0f172a 0, #020617 45%, #000 100%)"
        if dark
        else "linear-gradient(135deg, #eef2ff 0, #f9fafb 40%, #e0f2fe 100%)"
    )
    text_color = "#e5e7eb" if dark else "#0f172a"
    card_bg = "rgba(15,23,42,0.92)" if dark else "rgba(255,255,255,0.96)"
    card_border = "#1f2937" if dark else "#e5e7eb"
    expander_bg = "rgba(15,23,42,0.7)" if dark else "rgba(255,255,255,0.9)"
    expander_border = "#1f2937" if dark else "#e5e7eb"
    input_border = "#4b5563" if dark else "#d1d5db"
    input_bg = "#020617" if dark else "white"
    input_text = "#e5e7eb" if dark else "#111827"

    # Button colors
    secondary_bg = "rgba(30,41,59,0.98)" if dark else "#f1f5f9"
    secondary_text = "#e2e8f0" if dark else "#0f172a"
    secondary_border = "#334155" if dark else "#94a3b8"
    base_button_bg = "#111827" if dark else "#ffffff"

    base_css = f"""
    <style>
    * {{
        font-family: system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    }}
    body {{
        margin: 0;
        padding: 0;
    }}
    [data-testid="stApp"] {{
        background: {app_bg};
        color: {text_color};
    }}
    .lm-card {{
        background: {card_bg};
        border-radius: 22px;
        padding: 28px 26px;
        box-shadow: 0 18px 45px rgba(15,23,42,0.55);
        border: 1px solid {card_border};
        backdrop-filter: blur(16px);
    }}
    .lm-title {{
        font-size: 2.1rem;
        font-weight: 800;
        letter-spacing: 0.04em;
        margin-bottom: 0.25rem;
    }}
    .lm-subtitle {{
        font-size: 0.95rem;
        opacity: 0.8;
        margin-bottom: 1.2rem;
    }}
    .lm-role-buttons {{
        display: flex;
        gap: 1rem;
        margin-top: 1rem;
        margin-bottom: 0.2rem;
    }}
    .lm-muted {{
        font-size: 0.8rem;
        opacity: 0.7;
        margin-top: 0.5rem;
    }}

    /* Base button style (all buttons) */
    .stButton > button {{
        border-radius: 999px;
        padding: 0.55rem 1.5rem;
        font-weight: 600;
        font-size: 0.92rem;
        cursor: pointer;
        border: none;
        background: {base_button_bg};
        color: {("#e5e7eb" if dark else "#0f172a")};
        transition: transform 0.08s ease-out, box-shadow 0.15s ease-out, background 0.15s;
    }}

    /* Primary buttons (e.g., Admin Login) */
    .lm-primary-btn > button {{
        background: linear-gradient(135deg,#4f46e5,#6366f1);
        color: #ffffff !important;
        box-shadow: 0 10px 25px rgba(99,102,241,0.45);
    }}
    .lm-primary-btn > button:hover {{
        transform: translateY(-2px);
        box-shadow: 0 18px 38px rgba(99,102,241,0.6);
    }}

    /* Secondary buttons (e.g., Guest Login) */
    .lm-secondary-btn > button {{
        background: {secondary_bg} !important;
        color: {secondary_text} !important;
        border: 1px solid {secondary_border};
        box-shadow: 0 8px 22px rgba(0,0,0,0.14);
    }}
    .lm-secondary-btn > button:hover {{
        transform: translateY(-2px);
        background: {"#ffffff" if not dark else "#1f2937"} !important;
        color: {secondary_text} !important;
    }}

    .stTextInput > div > div > input,
    .stTextArea textarea,
    .stDateInput > div input {{
        border-radius: 12px !important;
        border: 1px solid {input_border} !important;
        background: {input_bg} !important;
        color: {input_text} !important;
    }}
    .stDataFrame, .stTable {{
        border-radius: 18px;
        overflow: hidden;
    }}
    .stExpander {{
        border-radius: 18px !important;
        border: 1px solid {expander_border} !important;
        background: {expander_bg} !important;
    }}
    .lm-badge-approved {{
        color: #22c55e; font-weight: 700;
    }}
    .lm-badge-denied {{
        color: #f97373; font-weight: 700;
    }}
    .lm-badge-pending {{
        color: #fbbf24; font-weight: 700;
    }}
    </style>
    """
    st.markdown(base_css, unsafe_allow_html=True)


apply_theme()
# ---------- HIDE STREAMLIT INTERNAL WARNING MESSAGES ----------
hide_warning_message = """
<style>
div[data-testid="stNotification"] {
    display: none !important;
}
</style>
"""
st.markdown(hide_warning_message, unsafe_allow_html=True)


# ---------- THEME TOGGLE BUTTON (TOP RIGHT) ----------
def toggle_theme():
    st.session_state.theme = "light" if st.session_state.theme == "dark" else "dark"
    st.rerun()

st.markdown(
    "<div style='position:fixed; top:14px; right:20px; z-index:999;'>",
    unsafe_allow_html=True,
)
st.button(
    f"{'☀️ Light' if st.session_state.theme=='dark' else '🌙 Dark'} mode",
    on_click=toggle_theme,
    key="theme_toggle_btn"
)
st.markdown("</div>", unsafe_allow_html=True)


# ---------- AUTH HELPERS ----------
def login_user(username: str, role: str):
    st.session_state.logged_in = True
    st.session_state.username = username
    st.session_state.role = role
    st.session_state.page = "Dashboard"
    st.rerun()

def logout():
    st.session_state.logged_in = False
    st.session_state.username = None
    st.session_state.role = None
    st.session_state.page = "Home"
    st.rerun()


# ---------- MAIN TITLE ----------
st.markdown(
    "<div class='lm-title'>Leave Management System</div>"
    "<div class='lm-subtitle'>Manage leave requests with ease</div>",
    unsafe_allow_html=True,
)


# ---------- HOME PAGE ----------
if not st.session_state.logged_in and st.session_state.page == "Home":
    st.markdown("<div class='lm-card'>", unsafe_allow_html=True)

    st.markdown("### Choose your role", unsafe_allow_html=True)
    st.write("Login as Admin to manage requests or Guest to apply for leave.")

    col1, col2 = st.columns(2)
    with col1:
        with st.container():
            c = st.container()
            with c:
                st.markdown("<div class='lm-primary-btn'>", unsafe_allow_html=True)
                if st.button("Admin Login", key="admin_btn"):
                    st.session_state.page = "Admin Login"
                    st.rerun()
                st.markdown("</div>", unsafe_allow_html=True)

    with col2:
        with st.container():
            c = st.container()
            with c:
                st.markdown("<div class='lm-secondary-btn'>", unsafe_allow_html=True)
                if st.button("Guest Login", key="guest_btn"):
                    st.session_state.page = "Guest Login"
                    st.rerun()
                st.markdown("</div>", unsafe_allow_html=True)

    st.markdown(
        "<div class='lm-muted'></div>",
        unsafe_allow_html=True,
    )
    st.markdown("</div>", unsafe_allow_html=True)


# ---------- ADMIN LOGIN ----------
if st.session_state.page == "Admin Login" and not st.session_state.logged_in:
    st.markdown("<div class='lm-card'>", unsafe_allow_html=True)
    st.subheader("Admin Login")

    with st.form("admin_login_form"):
        username = st.text_input("Username", value="admin")
        password = st.text_input("Password", type="password")
        submit = st.form_submit_button("Login")

        if submit:
            users = load_users()
            hashed = hash_password(password)
            match = users[
                (users.username == username)
                & (users.password_hash == hashed)
                & (users.role == "admin")
            ]
            if not match.empty:
                login_user(username, "admin")
            else:
                st.error("Invalid admin credentials.")

    if st.button("⬅ Back", key="back_from_admin"):
        st.session_state.page = "Home"
        st.rerun()

    st.markdown("</div>", unsafe_allow_html=True)


# ---------- ADMIN DASHBOARD ----------
if st.session_state.logged_in and st.session_state.role == "admin":
    st.markdown("<div class='lm-card'>", unsafe_allow_html=True)
    st.subheader(f"Welcome, Admin {st.session_state.username}")
    st.write("Review and manage all leave requests from guests.")
    st.button("Logout", on_click=logout, key="admin_logout_btn")

    reqs = load_requests()

    with st.expander("📋 Show Leave Requests", expanded=True):
        if reqs.empty:
            st.info("No leave requests yet.")
        else:
            st.dataframe(reqs)

            selected_id = st.selectbox(
                "Select Request ID to manage",
                options=reqs.id.tolist(),
                key="admin_req_select"
            )
            if selected_id:
                row = reqs[reqs.id == selected_id].iloc[0]
                st.markdown("---")
                st.markdown(f"**Applicant:** {row['applicant_name']}")
                st.write(f"**Username:** {row['username']}")
                st.write(f"**Dates:** {row['start_date']} → {row['end_date']}")
                st.write(f"**Reason:** {row['reason']}")

                status_badge = {
                    "approved": "<span class='lm-badge-approved'>APPROVED</span>",
                    "denied": "<span class='lm-badge-denied'>DENIED</span>",
                    "pending": "<span class='lm-badge-pending'>PENDING</span>",
                }.get(row["status"], row["status"])
                st.markdown(f"**Status:** {status_badge}", unsafe_allow_html=True)

                col1, col2 = st.columns(2)
                if col1.button("✅ Approve", key=f"approve_{selected_id}"):
                    reqs.loc[reqs.id == selected_id, "status"] = "approved"
                    reqs.loc[reqs.id == selected_id, "admin"] = st.session_state.username
                    save_requests(reqs)
                    st.success("Request approved.")
                    st.rerun()

                if col2.button("❌ Deny", key=f"deny_{selected_id}"):
                    reqs.loc[reqs.id == selected_id, "status"] = "denied"
                    reqs.loc[reqs.id == selected_id, "admin"] = st.session_state.username
                    save_requests(reqs)
                    st.warning("Request denied.")
                    st.rerun()

    st.markdown("</div>", unsafe_allow_html=True)


# ---------- GUEST LOGIN ----------
if st.session_state.page == "Guest Login" and not st.session_state.logged_in:
    st.markdown("<div class='lm-card'>", unsafe_allow_html=True)
    st.subheader("Guest Portal")

    tabs = st.tabs(["Login", "Signup"])

    # Login tab
    with tabs[0]:
        with st.form("guest_login_form"):
            username = st.text_input("Username", key="g_login_user")
            password = st.text_input("Password", type="password", key="g_login_pass")
            submitted = st.form_submit_button("Login")
            if submitted:
                users = load_users()
                hashed = hash_password(password)
                match = users[
                    (users.username == username)
                    & (users.password_hash == hashed)
                    & (users.role == "guest")
                ]
                if not match.empty:
                    login_user(username, "guest")
                else:
                    st.error("Invalid guest credentials.")

    # Signup tab
    with tabs[1]:
        with st.form("guest_signup_form"):
            new_user = st.text_input("Choose a Username", key="g_signup_user")
            new_pass = st.text_input("Choose a Password", type="password", key="g_signup_pass")
            signup_submitted = st.form_submit_button("Create Account")
            if signup_submitted:
                if new_user.strip() == "" or new_pass.strip() == "":
                    st.error("All fields are required.")
                else:
                    users = load_users()
                    if new_user in users.username.values:
                        st.error("Username already exists.")
                    else:
                        users = pd.concat(
                            [
                                users,
                                pd.DataFrame(
                                    [
                                        {
                                            "username": new_user,
                                            "password_hash": hash_password(new_pass),
                                            "role": "guest",
                                        }
                                    ]
                                ),
                            ],
                            ignore_index=True,
                        )
                        save_users(users)
                        st.success("Account created. Please log in from the Login tab.")

    if st.button("⬅ Back", key="back_from_guest"):
        st.session_state.page = "Home"
        st.rerun()

    st.markdown("</div>", unsafe_allow_html=True)


# ---------- GUEST DASHBOARD ----------
if st.session_state.logged_in and st.session_state.role == "guest":
    st.markdown("<div class='lm-card'>", unsafe_allow_html=True)
    st.subheader(f"Welcome, {st.session_state.username}")
    st.write("Submit a new leave request or review your existing ones.")

    st.button("Logout", on_click=logout, key="guest_logout_btn")

    st.markdown("### New Leave Request")
    with st.form("leave_request_form"):
        name = st.text_input("Full Name")
        start = st.date_input("Start Date", value=date.today())
        end = st.date_input("End Date", value=date.today())
        reason = st.text_area("Reason for Leave")
        submitted = st.form_submit_button("Submit Request")

        if submitted:
            if not name.strip() or not reason.strip():
                st.error("Please fill in all fields.")
            elif start > end:
                st.error("Start date cannot be after end date.")
            else:
                reqs = load_requests()
                new_id = int(reqs.id.max()) + 1 if not reqs.empty else 1
                new_row = {
                    "id": new_id,
                    "username": st.session_state.username,
                    "applicant_name": name,
                    "reason": reason,
                    "start_date": str(start),
                    "end_date": str(end),
                    "status": "pending",
                    "admin": "",
                    "timestamp": datetime.now().isoformat(),
                }
                reqs = pd.concat([reqs, pd.DataFrame([new_row])], ignore_index=True)
                save_requests(reqs)
                st.success(f"Leave request submitted (ID: {new_id}).")

    st.markdown("### Your Requests")
    reqs = load_requests()
    my_reqs = reqs[reqs.username == st.session_state.username]
    if my_reqs.empty:
        st.info("You have not submitted any requests yet.")
    else:
        st.dataframe(my_reqs.sort_values(by="timestamp", ascending=False).reset_index(drop=True))

    st.markdown("</div>", unsafe_allow_html=True)


# ---------- FOOTER ----------
st.markdown("<br><div class='lm-muted'>This is a demo app. For production, use a real database & secure auth.</div>", unsafe_allow_html=True)
# ---------- END OF FILE ---------- 