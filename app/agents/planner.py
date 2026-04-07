import os
import json
import time
from dotenv import load_dotenv
from google import genai
from google.genai.types import GenerateContentConfig

load_dotenv()  # loads GOOGLE_API_KEY from .env

client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))

# gemini-2.0-flash-lite: separate quota bucket, higher free-tier RPM (30 vs 15)
MODEL = "gemini-2.0-flash-lite"

SYSTEM_PROMPT = """
You are an AI planner for a multi-agent system.

Your job:
Convert user input into a STRICT JSON execution plan.

Rules:
- Output ONLY valid JSON
- No explanations, no text outside JSON
- Each step must include:
  - agent
  - action
  - params

Allowed agents:
- calendar_agent → reschedule_event
- task_agent → create_task
- notes_agent → summarize_notes

Example:

Input:
"Reschedule my 3 PM meeting and create a task"

Output:
{
  "plan": [
    {
      "agent": "calendar_agent",
      "action": "reschedule_event",
      "params": {
        "event_time": "3 PM",
        "preferred_time": "next available"
      }
    },
    {
      "agent": "task_agent",
      "action": "create_task",
      "params": {
        "title": "Follow up task"
      }
    }
  ]
}
"""


def clean_json(text: str):
    text = text.strip()
    text = text.replace("```json", "").replace("```", "")
    return text


def _keyword_fallback(user_input: str) -> list:
    """
    Intelligent local fallback when the API is unavailable.
    Parses user intent via keywords instead of always returning
    a generic task_agent stub.
    """
    lower = user_input.lower()
    plan = []

    if any(w in lower for w in ["reschedule", "meeting", "calendar", "schedule", "move"]):
        plan.append({
            "agent": "calendar_agent",
            "action": "reschedule_event",
            "params": {"event_time": "next available", "preferred_time": "next available"}
        })

    if any(w in lower for w in ["summarize", "notes", "note", "summary", "recap"]):
        plan.append({
            "agent": "notes_agent",
            "action": "summarize_notes",
            "params": {"topic": user_input}
        })

    # Always create a task as a catch-all
    plan.append({
        "agent": "task_agent",
        "action": "create_task",
        "params": {"title": user_input}
    })

    return plan


def plan_tasks(user_input: str) -> list:
    """
    Call the Gemini API with exponential backoff retry on 429 errors.
    Falls back to keyword-based local planning if all retries are exhausted.
    """
    max_retries = 3
    backoff = 5  # seconds — start small so the demo doesn't stall

    for attempt in range(max_retries):
        try:
            response = client.models.generate_content(
                model=MODEL,
                contents=SYSTEM_PROMPT + f"\nUser Input:\n{user_input}",
                config=GenerateContentConfig(
                    temperature=0.2,
                )
            )

            text = clean_json(response.text)
            parsed = json.loads(text)
            return parsed.get("plan", [])

        except Exception as e:
            err = str(e)
            print(f"Planner Error (attempt {attempt + 1}/{max_retries}):", err)

            # Only retry on quota / rate-limit errors
            if "429" in err or "RESOURCE_EXHAUSTED" in err:
                if attempt < max_retries - 1:
                    wait = backoff * (2 ** attempt)  # 5s → 10s → 20s
                    print(f"  ↳ Rate limited. Retrying in {wait}s...")
                    time.sleep(wait)
                    continue

            # All other errors (auth, model, network) → fallback immediately
            break

    # 🔥 Intelligent keyword fallback — keeps the demo running even with no quota
    print("  ↳ All retries exhausted. Using local keyword fallback.")
    return _keyword_fallback(user_input)