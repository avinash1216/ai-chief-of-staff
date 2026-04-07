import os
import datetime
from dotenv import load_dotenv

load_dotenv()  # ensure GOOGLE_APPLICATION_CREDENTIALS is set before connecting

_db = None
_db_available = None  # None = untested, True = OK, False = unavailable


def _get_db():
    """
    Lazy Firestore client with availability check.
    Returns None (instead of raising) if Firestore isn't set up yet.
    """
    global _db, _db_available

    if _db_available is False:
        return None  # already know it's broken — skip the retry

    if _db is None:
        try:
            from google.cloud import firestore
            _db = firestore.Client()
            _db_available = True
            print("✅ Firestore connected successfully.")
        except Exception as e:
            _db_available = False
            print(f"⚠️  Firestore unavailable — running without persistence. Reason: {e}")
            return None

    return _db


# 🔹 Save workflow
def save_workflow(workflow_id, user_id, input_text, steps, result):
    db = _get_db()
    if db is None:
        print(f"⚠️  Skipping save_workflow ({workflow_id}) — Firestore not available.")
        return

    try:
        db.collection("workflows").document(workflow_id).set({
            "workflow_id": workflow_id,
            "user_id": user_id,
            "input": input_text,
            "steps": steps,
            "result": result,
            "status": result.get("verification", {}).get("status"),
            "created_at": datetime.datetime.utcnow()
        })
    except Exception as e:
        print(f"⚠️  save_workflow failed: {e}")


# 🔹 Save task
def save_task(task_data):
    db = _get_db()
    if db is None:
        print(f"⚠️  Skipping save_task ({task_data.get('task_id')}) — Firestore not available.")
        return

    try:
        db.collection("tasks").document(task_data["task_id"]).set(task_data)
    except Exception as e:
        print(f"⚠️  save_task failed: {e}")


# 🔹 Get recent workflows
def get_recent_workflows(user_id, limit=5):
    db = _get_db()
    if db is None:
        return []

    try:
        from google.cloud import firestore
        from google.cloud.firestore_v1.base_query import FieldFilter
        docs = (
            db.collection("workflows")
            .where(filter=FieldFilter("user_id", "==", user_id))
            .order_by("created_at", direction=firestore.Query.DESCENDING)
            .limit(limit)
            .stream()
        )
        return [doc.to_dict() for doc in docs]
    except Exception as e:
        print(f"⚠️  get_recent_workflows failed: {e}")
        return []


# 🔹 Get all tasks
def get_tasks(user_id):
    db = _get_db()
    if db is None:
        return []

    try:
        from google.cloud.firestore_v1.base_query import FieldFilter
        docs = (
            db.collection("tasks")
            .where(filter=FieldFilter("user_id", "==", user_id))
            .stream()
        )
        return [doc.to_dict() for doc in docs]
    except Exception as e:
        print(f"⚠️  get_tasks failed: {e}")
        return []
