import os
import secrets
from flask import Flask, jsonify, request, send_from_directory
from backend.store import (
    load_db,
    save_db,
    record_daily_login,
    ensure_daily_five,
    shuffle_daily_five,
    mark_problem_revised,
    merge_synced_problems,
)
from backend.platform_sync import fetch_leetcode_submissions, fetch_gfg_submissions
from backend.java_runner import run_java_code
from backend.test_case_bank import enrich_problem

app = Flask(__name__, static_folder="public", static_url_path="")

# In-memory session tokens mapping token -> username
SESSIONS = {}


def _get_auth_user(db: dict):
    auth_header = request.headers.get("Authorization", "")
    token = auth_header.replace("Bearer ", "").strip()
    username = SESSIONS.get(token)
    if not username or username not in db["users"]:
        return None, None
    return username, db["users"][username]


def _serialize_user(user: dict) -> dict:
    daily = ensure_daily_five(user)
    return {
        "username": user["username"],
        "displayName": user["displayName"],
        "platforms": user["platforms"],
        "streak": user["streak"],
        "dailyProblems": daily,
        "allProblems": user["problems"],
        "completedToday": len(user["dailyQueue"].get("completedIds", [])),
        "totalBankCount": len(user["problems"]),
    }


@app.route("/")
def index():
    return send_from_directory("public", "index.html")


@app.route("/api/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    username = (data.get("username") or "").strip().lower()
    password = data.get("password") or ""

    db = load_db()
    user = db["users"].get(username)
    if not user or user["password"] != password:
        return jsonify({"error": "Invalid username or password."}), 401

    record_daily_login(user)
    ensure_daily_five(user)
    save_db(db)

    token = secrets.token_hex(24)
    SESSIONS[token] = username
    return jsonify({"token": token, "user": _serialize_user(user)})


@app.route("/api/me", methods=["GET"])
def me():
    db = load_db()
    _, user = _get_auth_user(db)
    if not user:
        return jsonify({"error": "Unauthorized"}), 401

    record_daily_login(user)
    ensure_daily_five(user)
    save_db(db)
    return jsonify({"user": _serialize_user(user)})


@app.route("/api/platforms", methods=["POST"])
def update_platforms():
    db = load_db()
    _, user = _get_auth_user(db)
    if not user:
        return jsonify({"error": "Unauthorized"}), 401

    data = request.get_json(silent=True) or {}
    lc_user = (data.get("leetcode") or "").strip()
    gfg_user = (data.get("geeksforgeeks") or "").strip()

    user["platforms"]["leetcode"] = lc_user
    user["platforms"]["geeksforgeeks"] = gfg_user

    sync_messages = []
    total_added = 0

    if lc_user:
        res = fetch_leetcode_submissions(lc_user)
        sync_messages.append(res["message"])
        if res["ok"]:
            total_added += merge_synced_problems(user, res["problems"])

    if gfg_user:
        res = fetch_gfg_submissions(gfg_user)
        sync_messages.append(res["message"])
        if res["ok"]:
            total_added += merge_synced_problems(user, res["problems"])

    # Refresh today's 5 if needed
    ensure_daily_five(user)
    save_db(db)

    return jsonify(
        {
            "user": _serialize_user(user),
            "addedCount": total_added,
            "messages": sync_messages,
        }
    )


@app.route("/api/sync", methods=["POST"])
def sync_platforms():
    db = load_db()
    _, user = _get_auth_user(db)
    if not user:
        return jsonify({"error": "Unauthorized"}), 401

    lc_user = user["platforms"].get("leetcode", "")
    gfg_user = user["platforms"].get("geeksforgeeks", "")
    sync_messages = []
    total_added = 0

    if lc_user:
        res = fetch_leetcode_submissions(lc_user)
        sync_messages.append(res["message"])
        if res["ok"]:
            total_added += merge_synced_problems(user, res["problems"])
    else:
        sync_messages.append("LeetCode username not connected.")

    if gfg_user:
        res = fetch_gfg_submissions(gfg_user)
        sync_messages.append(res["message"])
        if res["ok"]:
            total_added += merge_synced_problems(user, res["problems"])
    else:
        sync_messages.append("GeeksforGeeks username not connected.")

    ensure_daily_five(user)
    save_db(db)
    return jsonify(
        {
            "user": _serialize_user(user),
            "addedCount": total_added,
            "messages": sync_messages,
        }
    )


@app.route("/api/problems/add", methods=["POST"])
def add_problem():
    db = load_db()
    _, user = _get_auth_user(db)
    if not user:
        return jsonify({"error": "Unauthorized"}), 401

    data = request.get_json(silent=True) or {}
    title = (data.get("title") or "").strip()
    if not title:
        return jsonify({"error": "Problem title is required."}), 400

    prob = enrich_problem(
        {
            "title": title,
            "platform": data.get("platform") or "LeetCode",
            "difficulty": data.get("difficulty") or "Medium",
            "description": data.get("description") or "",
            "testCases": data.get("testCases") or [],
        }
    )
    merge_synced_problems(user, [prob])
    save_db(db)
    return jsonify({"user": _serialize_user(user), "problem": prob})


@app.route("/api/run-java", methods=["POST"])
def run_java():
    db = load_db()
    _, user = _get_auth_user(db)
    if not user:
        return jsonify({"error": "Unauthorized"}), 401

    data = request.get_json(silent=True) or {}
    code = data.get("code") or ""
    problem_id = data.get("problemId")
    test_cases = data.get("testCases")

    if not code.strip():
        return jsonify({"error": "Java code cannot be empty."}), 400

    if not test_cases and problem_id:
        for p in user["problems"]:
            if p["id"] == problem_id:
                test_cases = p.get("testCases", [])
                break

    if not test_cases:
        test_cases = [{"input": "", "expectedOutput": ""}]

    result = run_java_code(code, test_cases)

    if result.get("allPassed") and problem_id:
        mark_problem_revised(user, problem_id)
        save_db(db)

    return jsonify({"execution": result, "user": _serialize_user(user)})


@app.route("/api/shuffle-daily", methods=["POST"])
def shuffle_daily():
    db = load_db()
    _, user = _get_auth_user(db)
    if not user:
        return jsonify({"error": "Unauthorized"}), 401

    shuffle_daily_five(user)
    save_db(db)
    return jsonify({"user": _serialize_user(user)})


@app.route("/api/mark-revised", methods=["POST"])
def mark_revised():
    db = load_db()
    _, user = _get_auth_user(db)
    if not user:
        return jsonify({"error": "Unauthorized"}), 401

    data = request.get_json(silent=True) or {}
    problem_id = data.get("problemId")
    if not problem_id:
        return jsonify({"error": "problemId is required."}), 400

    mark_problem_revised(user, problem_id)
    save_db(db)
    return jsonify({"user": _serialize_user(user)})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="127.0.0.1", port=port, debug=True)
