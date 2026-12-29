import json
import os
from datetime import date, datetime, timedelta
from backend.test_case_bank import get_starter_bank, enrich_problem

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
DB_PATH = os.path.join(DATA_DIR, "db.json")


def _default_user(username: str, display_name: str, password: str) -> dict:
    return {
        "username": username,
        "displayName": display_name,
        "password": password,
        "platforms": {
            "leetcode": "",
            "geeksforgeeks": "",
        },
        "streak": {
            "current": 0,
            "longest": 0,
            "lastLoginDate": None,
            "activeDates": [],
        },
        "problems": get_starter_bank(),
        "dailyQueue": {
            "date": None,
            "problemIds": [],
            "completedIds": [],
        },
    }


def _init_db() -> dict:
    os.makedirs(DATA_DIR, exist_ok=True)
    if not os.path.exists(DB_PATH):
        db = {
            "users": {
                "jyothi": _default_user("jyothi", "Jyothi", "jyothi@123"),
                "fazeela": _default_user("fazeela", "Fazeela", "fazeela@123"),
                "rachana": _default_user("rachana", "Rachana", "rachana@123"),
            }
        }
        save_db(db)
        return db
    with open(DB_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def load_db() -> dict:
    return _init_db()


def save_db(db: dict) -> None:
    os.makedirs(DATA_DIR, exist_ok=True)
    with open(DB_PATH, "w", encoding="utf-8") as f:
        json.dump(db, f, indent=2)


def record_daily_login(user: dict) -> None:
    today_str = date.today().isoformat()
    streak = user["streak"]
    last_date = streak.get("lastLoginDate")

    if last_date == today_str:
        return

    yesterday_str = (date.today() - timedelta(days=1)).isoformat()
    if last_date == yesterday_str:
        streak["current"] = streak.get("current", 0) + 1
    else:
        streak["current"] = 1

    streak["longest"] = max(streak.get("longest", 0), streak["current"])
    streak["lastLoginDate"] = today_str
    if today_str not in streak["activeDates"]:
        streak["activeDates"].append(today_str)


def ensure_daily_five(user: dict) -> list:
    """Selects 5 questions for today from the user's answered/submitted problem bank."""
    today_str = date.today().isoformat()
    dq = user["dailyQueue"]

    if dq.get("date") != today_str or not dq.get("problemIds"):
        # Sort problems by least recently revised (never revised first), then revisedCount
        sorted_probs = sorted(
            user["problems"],
            key=lambda p: (
                0 if not p.get("lastRevisedAt") else 1,
                p.get("lastRevisedAt") or "",
                p.get("revisedCount", 0),
            ),
        )
        selected = [p["id"] for p in sorted_probs[:5]]
        dq["date"] = today_str
        dq["problemIds"] = selected
        dq["completedIds"] = []

    prob_map = {p["id"]: p for p in user["problems"]}
    daily_problems = []
    for pid in dq["problemIds"]:
        if pid in prob_map:
            item = dict(prob_map[pid])
            item["completedToday"] = pid in dq.get("completedIds", [])
            daily_problems.append(item)
    return daily_problems


def shuffle_daily_five(user: dict) -> list:
    """Shuffles and picks 5 new questions for today from the user's problem bank."""
    import random

    today_str = date.today().isoformat()
    probs = list(user["problems"])
    random.shuffle(probs)
    selected = [p["id"] for p in probs[:5]]
    user["dailyQueue"] = {
        "date": today_str,
        "problemIds": selected,
        "completedIds": [],
    }
    return ensure_daily_five(user)


def mark_problem_revised(user: dict, problem_id: str) -> None:
    now_iso = datetime.now().isoformat(timespec="seconds")
    for p in user["problems"]:
        if p["id"] == problem_id:
            p["lastRevisedAt"] = now_iso
            p["revisedCount"] = p.get("revisedCount", 0) + 1
            break
    dq = user["dailyQueue"]
    if problem_id in dq.get("problemIds", []) and problem_id not in dq.get("completedIds", []):
        dq["completedIds"].append(problem_id)


def merge_synced_problems(user: dict, new_problems: list) -> int:
    existing_ids = {p["id"] for p in user["problems"]}
    added = 0
    for raw in new_problems:
        prob = enrich_problem(raw)
        if prob["id"] not in existing_ids:
            user["problems"].insert(0, prob)
            existing_ids.add(prob["id"])
            added += 1
    return added
