
import pandas as pd
import time
import logging

from pathlib import Path
from datetime import datetime
from jinja2 import Template


# ==========================================
# 1. PROJECT FILE PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

CONTACTS_FILE = BASE_DIR / "data" / "contacts.csv"
REMINDERS_FILE = BASE_DIR / "data" / "reminders.csv"

LOG_FILE = BASE_DIR / "logs" / "automation.log"
REPORT_FILE = BASE_DIR / "outputs" / "reminder_report.csv"

SUBJECT_TEMPLATE_FILE = BASE_DIR / "templates" / "subject.txt"
MESSAGE_TEMPLATE_FILE = BASE_DIR / "templates" / "reminder.txt"

LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
REPORT_FILE.parent.mkdir(parents=True, exist_ok=True)


# ==========================================
# 2. LOGGING CONFIGURATION
# ==========================================

logging.basicConfig(
    filename=str(LOG_FILE),
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


# ==========================================
# 3. LOAD AND VALIDATE CONTACTS
# ==========================================

def load_contacts():
    try:
        contacts = pd.read_csv(CONTACTS_FILE)

        required_columns = {"name", "email"}

        if not required_columns.issubset(contacts.columns):
            raise ValueError(
                "contacts.csv must contain name and email columns"
            )

        for column in required_columns:
            if contacts[column].isna().any():
                raise ValueError(f"Missing value in contacts column: {column}")

            if (contacts[column].astype(str).str.strip() == "").any():
                raise ValueError(f"Empty value in contacts column: {column}")

        logging.info("Contacts loaded and validated successfully")

        return contacts

    except Exception as error:
        logging.error("Error loading contacts: %s", error)
        raise


# ==========================================
# 4. LOAD AND VALIDATE REMINDERS
# ==========================================

def load_reminders():
    try:
        reminders = pd.read_csv(REMINDERS_FILE)

        required_columns = {
            "reminder_id",
            "email",
            "subject",
            "message",
            "scheduled_at",
            "status"
        }

        if not required_columns.issubset(reminders.columns):
            raise ValueError(
                "reminders.csv is missing required columns"
            )

        for column in required_columns:
            if reminders[column].isna().any():
                raise ValueError(
                    f"Missing value in reminders column: {column}"
                )

            if (reminders[column].astype(str).str.strip() == "").any():
                raise ValueError(
                    f"Empty value in reminders column: {column}"
                )

        for scheduled_at in reminders["scheduled_at"]:
            datetime.strptime(
                str(scheduled_at).strip(),
                "%Y-%m-%d %H:%M"
            )

        logging.info("Reminders loaded and validated successfully")

        return reminders

    except Exception as error:
        logging.error("Error loading reminders: %s", error)
        raise


# ==========================================
# 5. GENERATE PERSONALIZED REMINDER
# ==========================================

def generate_email(name, subject, message, scheduled_at):
    try:
        with open(
            SUBJECT_TEMPLATE_FILE,
            "r",
            encoding="utf-8"
        ) as file:
            subject_template = Template(file.read())

        with open(
            MESSAGE_TEMPLATE_FILE,
            "r",
            encoding="utf-8"
        ) as file:
            message_template = Template(file.read())

        context = {
            "name": name,
            "subject": subject,
            "message": message,
            "scheduled_at": scheduled_at
        }

        email_subject = subject_template.render(context)
        email_message = message_template.render(context)

        logging.info(
            "Personalized reminder generated for %s",
            name
        )

        return email_subject, email_message

    except Exception as error:
        logging.error("Reminder template error: %s", error)
        raise


# ==========================================
# 6. SAVE REMINDER REPORT
# ==========================================

def save_report(reminder_id, email, subject, status):
    report_data = pd.DataFrame([{
        "reminder_id": reminder_id,
        "email": email,
        "subject": subject,
        "status": status,
        "processed_at": datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        )
    }])

    if REPORT_FILE.exists():
        report_data.to_csv(
            REPORT_FILE,
            mode="a",
            header=False,
            index=False
        )
    else:
        report_data.to_csv(
            REPORT_FILE,
            index=False
        )

    logging.info(
        "Report saved for reminder ID %s",
        reminder_id
    )


# ==========================================
# 7. PROCESS REMINDERS
# ==========================================

def process_reminders():
    contacts = load_contacts()
    reminders = load_reminders()

    logging.info("Reminder processing started")

    now = datetime.now()

    for index, reminder in reminders.iterrows():

        if str(reminder["status"]).strip().lower() != "pending":
            continue

        scheduled_time = datetime.strptime(
            str(reminder["scheduled_at"]).strip(),
            "%Y-%m-%d %H:%M"
        )

        if scheduled_time <= now:

            matching_contact = contacts[
                contacts["email"].astype(str).str.strip()
                == str(reminder["email"]).strip()
            ]

            if matching_contact.empty:
                print("Contact not found:", reminder["email"])

                logging.warning(
                    "Contact not found: %s",
                    reminder["email"]
                )
                continue

            name = matching_contact.iloc[0]["name"]

            try:
                email_subject, email_message = generate_email(
                    name=name,
                    subject=reminder["subject"],
                    message=reminder["message"],
                    scheduled_at=reminder["scheduled_at"]
                )

            except Exception:
                logging.exception(
                    "Failed to generate reminder for %s",
                    reminder["email"]
                )
                continue

            # DRY-RUN: Display reminder, do not send email
            print("\n========== REMINDER DUE ==========")
            print("To:", reminder["email"])
            print("Subject:", email_subject)
            print("\nMessage:")
            print(email_message)
            print("==================================")

            reminders.loc[index, "status"] = "completed"

            save_report(
                reminder["reminder_id"],
                reminder["email"],
                email_subject,
                "completed"
            )

            logging.info(
                "Reminder processed successfully for %s",
                reminder["email"]
            )

    reminders.to_csv(
        REMINDERS_FILE,
        index=False
    )

    logging.info("Reminder processing completed")


# ==========================================
# 8. REMINDER SUMMARY
# ==========================================

def show_reminder_summary():
    reminders = load_reminders()

    total_reminders = len(reminders)

    pending_reminders = (
        reminders["status"].astype(str).str.lower() == "pending"
    ).sum()

    completed_reminders = (
        reminders["status"].astype(str).str.lower() == "completed"
    ).sum()

    print("\n========== REMINDER SUMMARY ==========")
    print("Total reminders:", total_reminders)
    print("Pending reminders:", pending_reminders)
    print("Completed reminders:", completed_reminders)
    print("======================================\n")


# ==========================================
# 9. RUN REMINDER SCHEDULER
# ==========================================

def run_scheduler():
    print("\nEmail Automation & Reminder System")
    print("Reminder scheduler started!")
    print("Checking every 30 seconds...")
    print("Press CTRL + C to stop.\n")

    logging.info("Scheduler started")

    try:
        while True:
            process_reminders()
            show_reminder_summary()
            time.sleep(30)

    except KeyboardInterrupt:
        print("\nScheduler stopped.")
        logging.info("Scheduler stopped by user")


# ==========================================
# 10. MAIN ENTRY POINT
# ==========================================

if __name__ == "__main__":
    run_scheduler()
