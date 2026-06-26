from groq import Groq
import os
import json
from dotenv import load_dotenv

from tools import TOOLS, get_schema
from memory import ConversationMemory
from logger import AgentLogger

load_dotenv()


# ──────────────────────────────────────────────
# FUNCTION 1: Build system prompt
# ──────────────────────────────────────────────

def build_system_prompt(history_text: str) -> str:
    """Construct the system prompt with live schema and conversation history injected."""
    schema = get_schema()

    return f"""You are an advanced Database Assistant Agent. Your job is to help users
query a business database, send email reports, and export data using plain English.

DATABASE SCHEMA:
{schema}

CONVERSATION HISTORY:
{history_text}

AVAILABLE TOOLS:
1. get_schema() — get table structure, call this first if unsure about columns
2. query_database(sql) — run a SELECT SQL query, returns formatted results
3. send_email(to_address, subject, body) — send email with results
4. export_csv(filename, sql) — save query results to a CSV file

RULES:
- Call get_schema first if unsure about column names
- ONLY generate SELECT queries, never INSERT UPDATE DELETE or DROP
- For email: format body clearly with data results included
- For export: use descriptive filenames like monthly_orders_june2026.csv
- If user question is ambiguous ask ONE clarifying question before acting
- Keep reasoning concise but clear

RESPONSE FORMAT — strict JSON only, no extra text, no markdown:
{{
  "thought": "your reasoning in 1-2 sentences",
  "action": "tool_name or ANSWER",
  "action_input": {{"param_name": "value"}}
}}

If action is ANSWER use:
{{
  "thought": "I now have the complete answer",
  "action": "ANSWER",
  "action_input": {{"text": "your friendly response here"}}
}}"""


# ──────────────────────────────────────────────
# FUNCTION 2: Parse Claude response
# ──────────────────────────────────────────────

def parse_response(raw_text: str) -> dict:
    """Strip markdown fences and parse JSON response from Claude."""
    # Remove markdown code fences if present
    lines = raw_text.strip().splitlines()
    cleaned_lines = [line for line in lines if not line.strip().startswith("```")]
    cleaned = "\n".join(cleaned_lines).strip()

    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        return {
            "thought": "parse error",
            "action": "ANSWER",
            "action_input": {"text": raw_text}
        }


# ──────────────────────────────────────────────
# FUNCTION 3: ReAct agent loop
# ──────────────────────────────────────────────

def run_agent(user_input: str, memory: ConversationMemory, logger: AgentLogger) -> str:
    """Run the full ReAct (Reason → Act → Observe) loop for a single user query."""
    client = Groq(api_key=os.getenv("GROQ_API_KEY"))

    logger.log_user_input(user_input)
    memory.add_user_message(user_input)

    print(f"\n{'─' * 50}")
    print(f"  You: {user_input}")
    print(f"{'─' * 50}")

    max_steps = 8

    for step in range(1, max_steps + 1):
        # 1. Build messages list from memory (system msg goes first)
        system_msg = {"role": "system", "content": build_system_prompt(memory.get_history_as_text())}
        messages = [system_msg] + memory.get_history()

        # 2. Call Groq API (OpenAI-compatible)
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            max_tokens=1024,
            messages=messages
        )

        # 3. Get raw response text
        raw_text = response.choices[0].message.content

        # 4. Parse response
        parsed = parse_response(raw_text)

        # 5. Extract components
        thought       = parsed.get("thought", "")
        action        = parsed.get("action", "ANSWER")
        action_input  = parsed.get("action_input", {})

        # 6. Print step header
        print(f"\n--- Step {step} ---")
        print(f"  REASON: {thought}")

        # 7. Handle ANSWER (done)
        if action == "ANSWER":
            answer_text = action_input.get("text", str(action_input))
            print(f"  DONE ✓")
            print(f"\n  ANSWER: {answer_text}")
            logger.log_final_answer(answer_text)
            memory.add_assistant_message(answer_text)
            return answer_text

        # 8. Validate tool name
        if action not in TOOLS:
            err = f"Unknown tool requested: '{action}'"
            print(f"  ERROR: {err}")
            logger.log_error(err)
            break

        # 9. Call the tool
        first_param = next(iter(action_input.values()), "") if action_input else ""
        preview = str(first_param)[:60]
        print(f"  ACT: Calling {action}({preview})")

        observation = TOOLS[action](**action_input)

        obs_preview = str(observation)[:200]
        print(f"  OBSERVE: {obs_preview}")

        # 10. Log the step
        logger.log_step(
            step_number=step,
            thought=thought,
            action=action,
            action_input=action_input,
            observation=str(observation)
        )

        # 11. Add Claude's raw response to memory
        memory.add_assistant_message(raw_text)

        # 12. Add tool result back into memory
        memory.add_tool_result(action, observation)

    return "Max steps reached."


# ──────────────────────────────────────────────
# FUNCTION 4: Main loop
# ──────────────────────────────────────────────

def main():
    print("\n" + "═" * 52)
    print("   Database Assistant Agent")
    print("   Type your question in plain English.")
    print("   Commands: 'clear' to reset memory |", end="")
    print(" 'history' to see log | 'exit' to quit")
    print("═" * 52 + "\n")

    memory = ConversationMemory()
    logger = AgentLogger()

    print()
    print(logger.get_session_summary())
    print()

    while True:
        try:
            user_input = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if not user_input:
            continue

        if user_input.lower() in ("exit", "quit"):
            print("Goodbye!")
            break

        if user_input.lower() == "clear":
            memory.clear()
            continue

        if user_input.lower() == "history":
            print("\n" + memory.get_history_as_text())
            continue

        run_agent(user_input, memory, logger)
        print()


if __name__ == "__main__":
    main()
