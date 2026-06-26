class ConversationMemory:
    """Manages conversation history for a single agent session."""

    def __init__(self, max_history=10):
        self.history = []
        self.max_history = max_history

    # ──────────────────────────────────────────
    # Add messages
    # ──────────────────────────────────────────

    def add_user_message(self, content):
        """Append a user message and trim if over max_history."""
        self.history.append({"role": "user", "content": content})
        if len(self.history) > self.max_history:
            self.history.pop(0)

    def add_assistant_message(self, content):
        """Append an assistant message and trim if over max_history."""
        self.history.append({"role": "assistant", "content": content})
        if len(self.history) > self.max_history:
            self.history.pop(0)

    def add_tool_result(self, tool_name, result):
        """Append a tool result as a user-role message (no trimming needed)."""
        self.history.append({
            "role": "user",
            "content": f"Tool '{tool_name}' returned: {result}"
        })

    # ──────────────────────────────────────────
    # Retrieve history
    # ──────────────────────────────────────────

    def get_history(self):
        """Return the full history list."""
        return self.history

    def get_history_as_text(self):
        """Return the last 5 messages as a formatted string for system prompt injection."""
        if not self.history:
            return "No previous conversation."

        recent = self.history[-5:]
        lines = []
        for msg in recent:
            role_label = "[USER]" if msg["role"] == "user" else "[AGENT]"
            lines.append(f"{role_label}: {msg['content']}")

        return "\n".join(lines)

    # ──────────────────────────────────────────
    # Utilities
    # ──────────────────────────────────────────

    def clear(self):
        """Reset history to empty."""
        self.history = []
        print("Memory cleared.")

    def get_summary(self):
        """Return a short summary of current memory usage."""
        return f"Session has {len(self.history)} messages in memory."


# ──────────────────────────────────────────────
# Quick test
# ──────────────────────────────────────────────
if __name__ == "__main__":
    memory = ConversationMemory()

    memory.add_user_message("Show me all customers from Colombo.")
    memory.add_user_message("What is the total revenue from orders?")
    memory.add_assistant_message("The total revenue from all orders is Rs. 216,000.")

    print("--- Conversation History (last 5) ---")
    print(memory.get_history_as_text())
    print()
    print(memory.get_summary())
