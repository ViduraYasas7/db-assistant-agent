import sqlite3
import smtplib
import os
import csv
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv

load_dotenv()

DB_PATH = "business.db"


# ──────────────────────────────────────────────
# TOOL 1: get_schema
# ──────────────────────────────────────────────
def get_schema():
    """Return a formatted string of all tables and their columns in business.db."""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
        tables = cursor.fetchall()

        if not tables:
            conn.close()
            return "No tables found in database."

        output_lines = []
        for (table_name,) in tables:
            cursor.execute(f"PRAGMA table_info({table_name})")
            columns = cursor.fetchall()
            col_info = ", ".join(f"{col[1]} ({col[2]})" for col in columns)
            output_lines.append(f"Table: {table_name} -> Columns: {col_info}")

        conn.close()
        return "\n".join(output_lines)

    except Exception as e:
        return f"Error retrieving schema: {str(e)}"


# ──────────────────────────────────────────────
# TOOL 2: query_database
# ──────────────────────────────────────────────
def query_database(sql: str):
    """Execute a SELECT query and return results as a formatted table string."""
    if not sql.strip().upper().startswith("SELECT"):
        return "Error: Only SELECT queries allowed for safety."

    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(sql)

        columns = [desc[0] for desc in cursor.description]
        rows = cursor.fetchall()
        conn.close()

        if not rows:
            return "Query returned no results."

        # Build formatted table with | separators
        col_widths = [len(col) for col in columns]
        for row in rows:
            for i, val in enumerate(row):
                col_widths[i] = max(col_widths[i], len(str(val)))

        def format_row(values):
            return "| " + " | ".join(str(v).ljust(col_widths[i]) for i, v in enumerate(values)) + " |"

        separator = "+-" + "-+-".join("-" * w for w in col_widths) + "-+"

        lines = [
            separator,
            format_row(columns),
            separator,
        ]
        for row in rows:
            lines.append(format_row(row))
        lines.append(separator)
        lines.append(f"({len(rows)} rows returned)")

        return "\n".join(lines)

    except Exception as e:
        return f"Error executing query: {str(e)}"


# ──────────────────────────────────────────────
# TOOL 3: send_email
# ──────────────────────────────────────────────
def send_email(to_address: str, subject: str, body: str):
    """Send an email via Gmail SMTP, or print mock output if credentials are missing."""
    email_address = os.getenv("EMAIL_ADDRESS", "").strip()
    email_password = os.getenv("EMAIL_PASSWORD", "").strip()

    # MOCK MODE — credentials not configured
    if not email_address or not email_password:
        print("\n" + "=" * 50)
        print("[MOCK EMAIL]")
        print(f"  To      : {to_address}")
        print(f"  Subject : {subject}")
        print(f"  Body    :\n{body}")
        print("=" * 50 + "\n")
        return (
            f"Mock email sent to {to_address} — "
            "add EMAIL_ADDRESS and EMAIL_PASSWORD to .env for real emails"
        )

    # REAL MODE — send via Gmail SMTP SSL
    try:
        msg = MIMEMultipart()
        msg["From"] = email_address
        msg["To"] = to_address
        msg["Subject"] = subject
        msg.attach(MIMEText(body, "plain"))

        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(email_address, email_password)
            server.sendmail(email_address, to_address, msg.as_string())

        return f"Email sent successfully to {to_address}"

    except Exception as e:
        return f"Error sending email: {str(e)}"


# ──────────────────────────────────────────────
# TOOL 4: export_csv
# ──────────────────────────────────────────────
def export_csv(filename: str, sql: str):
    """Run a SELECT query and export results to exports/{filename} as a CSV file."""
    if not sql.strip().upper().startswith("SELECT"):
        return "Error: Only SELECT queries allowed for safety."

    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(sql)

        columns = [desc[0] for desc in cursor.description]
        rows = cursor.fetchall()
        conn.close()

        os.makedirs("exports", exist_ok=True)
        filepath = os.path.join("exports", filename)

        with open(filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(columns)   # header row
            writer.writerows(rows)     # data rows

        return f"Exported {len(rows)} rows to exports/{filename}"

    except Exception as e:
        return f"Error exporting CSV: {str(e)}"


# ──────────────────────────────────────────────
# TOOLS REGISTRY
# ──────────────────────────────────────────────
TOOLS = {
    "get_schema":      get_schema,
    "query_database":  query_database,
    "send_email":      send_email,
    "export_csv":      export_csv,
}
