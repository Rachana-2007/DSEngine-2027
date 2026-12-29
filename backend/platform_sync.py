import requests
from backend.test_case_bank import enrich_problem, slugify


def fetch_leetcode_submissions(username: str, limit: int = 25) -> dict:
    """Fetches recent accepted/submitted questions from LeetCode's public GraphQL API."""
    if not username or not username.strip():
        return {"ok": False, "problems": [], "message": "No LeetCode username provided."}

    url = "https://leetcode.com/graphql"
    query = """
    query recentAcSubmissions($username: String!, $limit: Int!) {
      recentAcSubmissionList(username: $username, limit: $limit) {
        id
        title
        titleSlug
        timestamp
      }
    }
    """
    headers = {
        "Content-Type": "application/json",
        "Referer": f"https://leetcode.com/u/{username.strip()}/",
        "User-Agent": "Mozilla/5.0",
    }

    try:
        resp = requests.post(
            url,
            json={"query": query, "variables": {"username": username.strip(), "limit": limit}},
            headers=headers,
            timeout=10,
        )
        if resp.status_code != 200:
            return {
                "ok": False,
                "problems": [],
                "message": f"LeetCode returned HTTP {resp.status_code}.",
            }
        data = resp.json()
        submissions = (data.get("data") or {}).get("recentAcSubmissionList")
        if submissions is None:
            return {
                "ok": False,
                "problems": [],
                "message": "Could not find public submissions for this LeetCode username.",
            }

        seen = set()
        problems = []
        for sub in submissions:
            slug = sub.get("titleSlug") or slugify(sub.get("title", ""))
            if not slug or slug in seen:
                continue
            seen.add(slug)
            problems.append(
                enrich_problem(
                    {
                        "title": sub.get("title"),
                        "slug": slug,
                        "platform": "LeetCode",
                        "url": f"https://leetcode.com/problems/{slug}/",
                    }
                )
            )
        return {
            "ok": True,
            "problems": problems,
            "message": f"Synced {len(problems)} LeetCode problems for {username.strip()}.",
        }
    except Exception as exc:
        return {"ok": False, "problems": [], "message": f"LeetCode sync error: {exc}"}


def fetch_gfg_submissions(username: str) -> dict:
    """Fetches solved problems from GeeksforGeeks public API if available."""
    if not username or not username.strip():
        return {"ok": False, "problems": [], "message": "No GeeksforGeeks username provided."}

    handle = username.strip()
    url = f"https://practiceapi.geeksforgeeks.org/api/v1/user/problems/submissions/"
    headers = {"User-Agent": "Mozilla/5.0", "Content-Type": "application/json"}

    try:
        resp = requests.post(
            url,
            json={"handle": handle, "requestType": "", "year": "", "month": ""},
            headers=headers,
            timeout=10,
        )
        if resp.status_code != 200:
            return {
                "ok": False,
                "problems": [],
                "message": f"GeeksforGeeks returned HTTP {resp.status_code}.",
            }
        data = resp.json()
        result = data.get("result") or {}
        problems = []
        seen = set()

        # GFG groups solved problems by difficulty keys: School, Basic, Easy, Medium, Hard
        for diff, items in result.items():
            if not isinstance(items, dict):
                continue
            for _, info in items.items():
                if not isinstance(info, dict):
                    continue
                pname = info.get("pname") or info.get("question_name")
                slug = info.get("slug") or slugify(pname or "")
                if not pname or slug in seen:
                    continue
                seen.add(slug)
                problems.append(
                    enrich_problem(
                        {
                            "title": pname,
                            "slug": slug,
                            "platform": "GeeksforGeeks",
                            "difficulty": diff if diff in ("Easy", "Medium", "Hard") else "Easy",
                            "url": f"https://www.geeksforgeeks.org/problems/{slug}/1",
                        }
                    )
                )

        return {
            "ok": True,
            "problems": problems,
            "message": f"Synced {len(problems)} GeeksforGeeks problems for {handle}.",
        }
    except Exception as exc:
        return {"ok": False, "problems": [], "message": f"GeeksforGeeks sync error: {exc}"}
