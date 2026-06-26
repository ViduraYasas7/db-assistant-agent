# Database Assistant Agent 🤖

Talk to a SQLite database using plain English.
Powered by Anthropic Claude API with a full ReAct loop.

## What it does
- Query database using natural language — no SQL needed
- Sends email reports automatically via Gmail
- Exports results to CSV files
- Remembers previous questions in the same session
- Logs every agent step for full audit trail

## ReAct Loop

```
User Input
    │
    ▼
 REASON  ── Claude thinks about what tool to use
    │
    ▼
  ACT  ──── Claude calls the right tool
    │
    ▼
OBSERVE ─── Tool result is fed back to Claude
    │
    ▼
 (repeat up to 8 steps)
    │
    ▼
 ANSWER ─── Claude delivers final response
```

## Project Structure

```
DB_Agent_Project/
├── agent.py          # Main ReAct loop — run this
├── tools.py          # 4 agent tools (query, email, export, schema)
├── memory.py         # Conversation history per session
├── logger.py         # Step-by-step audit logging
├── exporter.py       # CSV and text report exports
├── database.py       # Creates business.db with sample data
├── requirements.txt  # Python dependencies
├── .env              # API keys and credentials (never commit)
├── .gitignore        # Git exclusions
├── exports/          # CSV and report files (auto-created)
└── logs/             # Session log files (auto-created)
```

## Setup

**1. Clone and enter the project**
```bash
git clone <your-repo-url>
cd DB_Agent_Project
```

**2. Install dependencies**
```bash
pip install -r requirements.txt
```

**3. Configure your credentials**

Copy `.env` and fill in your real values:
```
ANTHROPIC_API_KEY=your_anthropic_api_key_here
EMAIL_ADDRESS=your_gmail_address@gmail.com
EMAIL_PASSWORD=your_gmail_app_password_here
```

- Get your Anthropic API key → https://console.anthropic.com
- Gmail App Password → Google Account › Security › 2-Step Verification › App Passwords

**4. Create the database**
```bash
python database.py
```

**5. Run the agent**
```bash
python agent.py
```

## Example Questions

```
You: Show me all customers from Colombo
You: What is the total revenue from all orders?
You: Which customer has spent the most?
You: Export all orders to a CSV file
You: Send a sales summary to manager@company.com
You: Show me orders placed after June 10th 2026
```

## Session Commands

| Command     | Action                            |
|-------------|-----------------------------------|
| `clear`     | Reset conversation memory         |
| `history`   | Show last 5 messages              |
| `exit`      | Quit the agent                    |

## Available Tools

| Tool              | Description                              |
|-------------------|------------------------------------------|
| `get_schema()`    | Returns table structure from database    |
| `query_database(sql)` | Runs a SELECT query, returns table  |
| `send_email(to, subject, body)` | Sends email via Gmail SMTP |
| `export_csv(filename, sql)` | Exports query to CSV file     |

## Safety

- Only `SELECT` queries are allowed — no INSERT, UPDATE, DELETE or DROP
- Email runs in **mock mode** if `.env` credentials are missing
- All agent steps are logged to `logs/session_*.log`

## Database Schema

**customers** — id, name, email, city

**orders** — id, customer_id, product, amount, order_date

## Tech Stack

| Component     | Technology                  |
|---------------|-----------------------------|
| Agent Brain   | Claude claude-sonnet-4-6 (Anthropic) |
| Database      | SQLite (`business.db`)      |
| Language      | Python 3.10+                |
| Email         | Gmail SMTP SSL (port 465)   |
| Logging       | Built-in file logging       |
| CLI           | Built-in `input()` loop     |

## License

MIT — free to use and modify.
