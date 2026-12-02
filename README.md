# Email Automation & Reminder System

**Email Automation & Reminder System | Python, Streamlit, Pandas**

- Developed a Python-based reminder automation system with an interactive Streamlit dashboard.
- Implemented reminder scheduling, status tracking, and report generation.
- **Live Demo:** https://email-automation-reminder-system-m5tfpn7yterx3okejwtyvy.streamlit.app/
- **GitHub:** https://github.com/mr6975444-design/Email-Automation-Reminder-System

## Project Overview

The Email Automation & Reminder System is a Python-based application that manages scheduled reminders, generates personalized email messages using templates, and maintains processing reports.

The application currently operates in **dry-run mode**. It displays generated reminders in the terminal instead of sending real emails.

## Features

- Load contact information from CSV files.
- Load scheduled reminders from CSV files.
- Validate contact and reminder data.
- Generate personalized reminder messages using Jinja2 templates.
- Check scheduled reminders automatically.
- Track pending and completed reminders.
- Generate CSV reports.
- Maintain application logs.
- Run a continuous reminder scheduler.

## Technologies Used

- Python 3.11
- Pandas
- Jinja2
- Schedule
- Python-dotenv
- FastAPI
- SQLAlchemy
- Uvicorn

## Project Structure

```text
Email-Automation-Reminder-System/
│
├── data/
│   ├── contacts.csv
│   └── reminders.csv
│
├── templates/
│   ├── subject.txt
│   └── reminder.txt
│
├── src/
│   ├── __init__.py
│   └── automation.py
│
├── outputs/
│   └── reminder_report.csv
│
├── logs/
│   └── automation.log
│
├── docs/
├── images/
├── main.py
├── requirements.txt
├── README.md
├── .env
├── .env.example
└── .gitignore
```

## Installation

### 1. Clone or download the project

Open the project folder in VS Code.

### 2. Create a virtual environment

```bash
python3 -m venv venv
```

### 3. Activate the virtual environment

```bash
source venv/bin/activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

## How to Run

Start the application using:

```bash
python3 main.py
```

The scheduler checks for due reminders every 30 seconds.

Press `Control + C` to stop the application.

## Output Files

- `outputs/reminder_report.csv` stores processed reminder records.
- `logs/automation.log` stores application activity and errors.
- `data/reminders.csv` stores reminder details and their statuses.

## Testing

The project has been tested for:

- CSV data loading and validation.
- Date and time validation.
- Personalized reminder generation.
- Scheduled reminder processing.
- Status updates.
- Report generation.
- Logging.

## Safety and Testing

This project uses fictional test contacts and dry-run processing. It does not send real emails.

## Learning Outcomes

Through this project, I learned:

- Python programming and functions.
- Working with CSV files using Pandas.
- Using Jinja2 templates.
- Date and time handling.
- Logging and error handling.
- Virtual environment management.
- Building a scheduled automation workflow.

## Conclusion

The Email Automation & Reminder System demonstrates how Python can automate reminder management, generate personalized messages, and maintain organized records through a structured application.

## Project Links

- **Live Dashboard:** [View Email Automation Dashboard](https://email-automation-reminder-system-m5tfpn7yterx3okejwtyvy.streamlit.app/)
- **GitHub Repository:** [View Source Code](https://github.com/mr6975444-design/Email-Automation-Reminder-System)