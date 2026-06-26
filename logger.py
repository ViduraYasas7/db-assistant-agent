import os
import json
from datetime import datetime


class AgentLogger:
    """Logs every agent step to a session file for full audit trail."""

    def __init__(self, session_id=None):
        os.makedirs("logs", exist_ok=True)

        # Auto-generate session ID if not provided
        if session_id is None:
            session_id = datetime.now().strftime("session_%Y%m%d_%H%M%S")

        self.session_id = session_id
        self.log_file = f"logs/{self.session_id}.log"
        self.step_count = 0

        # Write session start header
        self._write(f"=== SESSION START: {self.session_id} ===")
        self._write(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        self._write("=" * 40)
        self._write("")

        print(f"Logger started. Log file: {self.log_file}")

    # ──────────────────────────────────────────
    # Log methods
    # ──────────────────────────────────────────

    def log_user_input(self, user_input: str):
        """Log the raw user query."""
        self._write("[USER INPUT]")
        self._write(user_input)
        self._write("")

    def log_step(self, step_number: int, thought: str, action: str,
                 action_input: dict, observation: str):
        """Log a single Reason/Act/Observe cycle step."""
        self.step_count += 1

        # Truncate long observations to keep log readable
        obs_display = (
            observation[:300] + " ..."
            if len(observation) > 300
            else observation
        )

        self._write(f"--- Step {step_number} ---")
        self._write(f"THOUGHT: {thought}")
        self._write(f"ACTION: {action}")
        self._write(f"INPUT: {json.dumps(action_input)}")
        self._write(f"OBSERVATION: {obs_display}")
        self._write("")

    def log_final_answer(self, answer: str):
        """Log the agent's final answer and step count."""
        self._write("[FINAL ANSWER]")
        self._write(answer)
        self._write(f"Total steps taken: {self.step_count}")
        self._write("=" * 40)
        self._write("")

    def log_error(self, error_message: str):
        """Log an error with a timestamp."""
        self._write(f"[ERROR]: {error_message}")
        self._write(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        self._write("")

    # ──────────────────────────────────────────
    # Summary
    # ──────────────────────────────────────────

    def get_session_summary(self):
        """Return a short summary of the current logging session."""
        return (
            f"Session:      {self.session_id}\n"
            f"Log file:     {self.log_file}\n"
            f"Steps logged: {self.step_count}"
        )

    # ──────────────────────────────────────────
    # Private helper
    # ──────────────────────────────────────────

    def _write(self, text: str):
        """Append a line to the log file."""
        with open(self.log_file, "a", encoding="utf-8") as f:
            f.write(text + "\n")


# ──────────────────────────────────────────────
# Quick test
# ──────────────────────────────────────────────
if __name__ == "__main__":
    logger = AgentLogger()

    logger.log_user_input("Show me all customers")

    logger.log_step(
        step_number=1,
        thought="The user wants to see all customers. I should query the customers table.",
        action="query_database",
        action_input={"sql": "SELECT * FROM customers"},
        observation="| id | name         | email            | city    |\n| 1  | Vidura Silva | vidura@gmail.com | Colombo |"
    )

    logger.log_final_answer(
        "Here are all 5 customers in the database. "
        "Colombo has 2 customers (Vidura Silva and Ashan Bandara)."
    )

    print()
    print(logger.get_session_summary())
    print()
    print("Check logs/ folder for the log file")
