
import streamlit as st
import pandas as pd
import plotly.express as px

from pathlib import Path
from datetime import datetime
from streamlit_calendar import calendar
from streamlit_autorefresh import st_autorefresh


# =====================================
# 1. PROJECT FILE PATHS
# =====================================

BASE_DIR = Path(__file__).resolve().parent

CONTACTS_FILE = BASE_DIR / "data" / "contacts.csv"
REMINDERS_FILE = BASE_DIR / "data" / "reminders.csv"
REPORT_FILE = BASE_DIR / "outputs" / "reminder_report.csv"


# =====================================
# 2. PAGE CONFIGURATION
# =====================================

st.set_page_config(
    page_title="Live Reminder Dashboard",
    page_icon="📧",
    layout="wide"
)


# =====================================
# 3. LIVE AUTO REFRESH
# =====================================

st_autorefresh(
    interval=5000,
    limit=None,
    key="live_dashboard_refresh"
)


# =====================================
# 4. CUSTOM CSS
# =====================================

st.markdown("""
<style>

    .block-container {
        padding-top: 2rem;
    }

    div[data-testid="stMetric"] {
        background-color: white;
        padding: 18px;
        border-radius: 12px;
        border: 1px solid #e5e7eb;
        box-shadow: 0 2px 5px rgba(0,0,0,0.04);
    }

    h1 {
        color: #243b64;
    }

</style>
""", unsafe_allow_html=True)


# =====================================
# 5. LOAD PROJECT DATA
# =====================================

def load_data():

    contacts = pd.read_csv(CONTACTS_FILE)

    reminders = pd.read_csv(REMINDERS_FILE)

    if REPORT_FILE.exists():

        reports = pd.read_csv(REPORT_FILE)

    else:

        reports = pd.DataFrame(
            columns=[
                "reminder_id",
                "email",
                "subject",
                "status",
                "processed_at"
            ]
        )

    return contacts, reminders, reports


try:

    contacts, reminders, reports = load_data()

except Exception as error:

    st.error(f"Unable to load project data: {error}")
    st.stop()


# =====================================
# 6. DATA VALIDATION
# =====================================

required_reminder_columns = {
    "reminder_id",
    "email",
    "subject",
    "message",
    "scheduled_at",
    "status"
}

required_contact_columns = {
    "name",
    "email"
}

if not required_reminder_columns.issubset(reminders.columns):

    st.error("reminders.csv is missing required columns.")
    st.stop()

if not required_contact_columns.issubset(contacts.columns):

    st.error("contacts.csv is missing required columns.")
    st.stop()


# =====================================
# 7. CALCULATE SUMMARY
# =====================================

reminders["status"] = (
    reminders["status"]
    .astype(str)
    .str.strip()
    .str.lower()
)

total_reminders = len(reminders)

pending_count = (
    reminders["status"] == "pending"
).sum()

completed_count = (
    reminders["status"] == "completed"
).sum()

other_count = (
    total_reminders - pending_count - completed_count
)

total_contacts = len(contacts)


# =====================================
# 8. SIDEBAR NAVIGATION
# =====================================

st.sidebar.title("📧 Reminder System")

st.sidebar.caption("Live Dashboard Navigation")

page = st.sidebar.radio(
    "Select a section",
    [
        "Overview",
        "Reminders",
        "Calendar",
        "Contacts",
        "Reports"
    ]
)

st.sidebar.divider()

st.sidebar.success("🟢 Live refresh is active")

st.sidebar.caption("Refresh interval: 5 seconds")

if st.sidebar.button("🔄 Refresh Now"):

    st.rerun()

st.sidebar.divider()

st.sidebar.info(
    "Dashboard is read-only. "
    "No real emails are sent."
)


# =====================================
# 9. MAIN HEADER
# =====================================

st.title("📧 Email Automation Dashboard")

st.write(
    "Monitor reminders, contacts, and processing activity."
)

st.caption(
    "Last page refresh: "
    + datetime.now().strftime("%d-%m-%Y %H:%M:%S")
)

st.divider()


# =====================================
# 10. OVERVIEW PAGE
# =====================================

if page == "Overview":

    st.subheader("System Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Reminders",
        total_reminders
    )

    col2.metric(
        "Pending Reminders",
        int(pending_count)
    )

    col3.metric(
        "Completed Reminders",
        int(completed_count)
    )

    col4.metric(
        "Total Contacts",
        total_contacts
    )

    st.divider()

    st.subheader("Reminder Status Distribution")

    status_data = pd.DataFrame({
        "Status": [
            "Pending",
            "Completed",
            "Other"
        ],

        "Count": [
            int(pending_count),
            int(completed_count),
            int(other_count)
        ]
    })

    status_data = status_data[
        status_data["Count"] > 0
    ]

    chart_col, summary_col = st.columns(2)

    with chart_col:

        if not status_data.empty:

            fig = px.pie(
                status_data,
                names="Status",
                values="Count",
                hole=0.5,
                title="Live Reminder Status"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        else:

            st.info("No reminder records available.")

    with summary_col:

        st.markdown("### Quick Summary")

        st.write(f"📋 Total reminders: {total_reminders}")

        st.write(f"⏳ Pending: {pending_count}")

        st.write(f"✅ Completed: {completed_count}")

        st.write(f"👥 Contacts: {total_contacts}")

    st.divider()

    st.subheader("Recent Reminder Records")

    st.dataframe(
        reminders.tail(10),
        use_container_width=True,
        hide_index=True
    )


# =====================================
# 11. REMINDERS PAGE
# =====================================

elif page == "Reminders":

    st.subheader("📋 Reminder Management")

    search_text = st.text_input(
        "Search by email or subject",
        placeholder="Enter email or subject..."
    )

    statuses = ["All"] + sorted(
        reminders["status"]
        .dropna()
        .unique()
        .tolist()
    )

    selected_status = st.selectbox(
        "Filter by status",
        statuses
    )

    filtered_reminders = reminders.copy()

    if selected_status != "All":

        filtered_reminders = filtered_reminders[
            filtered_reminders["status"] == selected_status
        ]

    if search_text.strip():

        search = search_text.strip()

        mask = (
            filtered_reminders["email"]
            .astype(str)
            .str.contains(search, case=False, na=False)
            |
            filtered_reminders["subject"]
            .astype(str)
            .str.contains(search, case=False, na=False)
        )

        filtered_reminders = filtered_reminders[mask]

    st.dataframe(
        filtered_reminders,
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        f"Showing {len(filtered_reminders)} reminder(s)."
    )


# =====================================
# 12. CALENDAR PAGE
# =====================================

elif page == "Calendar":

    st.subheader("📅 Live Reminder Calendar")

    events = []

    for _, reminder in reminders.iterrows():

        status = str(reminder["status"]).lower()

        event_color = (
            "#16a34a"
            if status == "completed"
            else "#2563eb"
        )

        try:

            scheduled_time = pd.to_datetime(
                reminder["scheduled_at"],
                errors="raise"
            )

            events.append({

                "title": str(reminder["subject"]),

                "start": scheduled_time.strftime(
                    "%Y-%m-%dT%H:%M:%S"
                ),

                "backgroundColor": event_color,

                "borderColor": event_color,

                "allDay": False

            })

        except (ValueError, TypeError):

            st.warning(
                f"Invalid scheduled date for reminder "
                f"{reminder['reminder_id']}"
            )

    calendar_options = {

        "initialView": "dayGridMonth",

        "headerToolbar": {

            "left": "prev,next today",

            "center": "title",

            "right": (
                "dayGridMonth,"
                "timeGridWeek,"
                "timeGridDay"
            )

        },

        "editable": False,

        "selectable": False,

        "height": 650

    }

    calendar(
        events=events,
        options=calendar_options
    )

    st.caption(
        "🔵 Blue = Pending | 🟢 Green = Completed"
    )

    st.info(
        "Calendar is read-only. "
        "It does not change reminder dates or statuses."
    )


# =====================================
# 13. CONTACTS PAGE
# =====================================

elif page == "Contacts":

    st.subheader("👥 Contact Directory")

    st.dataframe(
        contacts,
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        f"Total contacts: {total_contacts}"
    )


# =====================================
# 14. REPORTS PAGE
# =====================================

elif page == "Reports":

    st.subheader("📊 Reminder Processing Reports")

    if reports.empty:

        st.info(
            "No reminder reports are available yet."
        )

    else:

        st.dataframe(
            reports,
            use_container_width=True,
            hide_index=True
        )

        csv_data = reports.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(

            label="📥 Download Reminder Report",

            data=csv_data,

            file_name="reminder_report.csv",

            mime="text/csv"

        )


# =====================================
# 15. FOOTER
# =====================================

st.divider()

st.caption(
    "Email Automation & Reminder System | "
    "Python + Streamlit + Pandas + Plotly | "
    "Dry-run mode"
)
