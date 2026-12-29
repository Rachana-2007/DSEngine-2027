import re

KNOWN_PROBLEMS = {
    "two-sum": {
        "title": "Two Sum",
        "difficulty": "Easy",
        "topic": "Arrays & Hashing",
        "description": "Given an array of integers nums and an integer target, find the two numbers such that they add up to target and print their 0-based indices.",
        "conditions": "Input: First line is n (2 <= n <= 10^4), second line is n space-separated integers, third line is target. Output: Two space-separated 0-based indices. Exactly one valid solution exists.",
        "hint": "Use a HashMap to store each number's value and index as you iterate, and check if (target - nums[i]) already exists.",
        "starterCode": """import java.util.*;

public class Main {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt();
        int[] nums = new int[n];
        for (int i = 0; i < n; i++) nums[i] = sc.nextInt();
        int target = sc.nextInt();

        Map<Integer, Integer> map = new HashMap<>();
        for (int i = 0; i < n; i++) {
            int comp = target - nums[i];
            if (map.containsKey(comp)) {
                System.out.println(map.get(comp) + " " + i);
                return;
            }
            map.put(nums[i], i);
        }
    }
}""",
        "testCases": [
            {"input": "4\n2 7 11 15\n9", "expectedOutput": "0 1"},
            {"input": "3\n3 2 4\n6", "expectedOutput": "1 2"},
            {"input": "2\n3 3\n6", "expectedOutput": "0 1"},
        ],
    },
    "valid-parentheses": {
        "title": "Valid Parentheses",
        "difficulty": "Easy",
        "topic": "Stack",
        "description": "Given a string s containing just the characters '(', ')', '{', '}', '[' and ']', determine if the input string is valid.",
        "conditions": "Input: Single line string s (1 <= s.length <= 10^4). Output: Print true if every open bracket is closed by the same type in the correct order, otherwise false.",
        "hint": "Push the expected closing bracket onto a Stack whenever you see an opening bracket, and pop to verify when you see a closing bracket.",
        "starterCode": """import java.util.*;

public class Main {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        String s = sc.nextLine().trim();
        Deque<Character> stack = new ArrayDeque<>();
        for (char c : s.toCharArray()) {
            if (c == '(') stack.push(')');
            else if (c == '{') stack.push('}');
            else if (c == '[') stack.push(']');
            else if (stack.isEmpty() || stack.pop() != c) {
                System.out.println("false");
                return;
            }
        }
        System.out.println(stack.isEmpty() ? "true" : "false");
    }
}""",
        "testCases": [
            {"input": "()", "expectedOutput": "true"},
            {"input": "()[]{}", "expectedOutput": "true"},
            {"input": "(]", "expectedOutput": "false"},
            {"input": "([)]", "expectedOutput": "false"},
        ],
    },
    "maximum-subarray": {
        "title": "Maximum Subarray",
        "difficulty": "Medium",
        "topic": "Dynamic Programming / Kadane",
        "description": "Given an integer array nums, find the contiguous subarray (containing at least one number) which has the largest sum and print its sum.",
        "conditions": "Input: First line is n (1 <= n <= 10^5), second line is n space-separated integers (-10^4 <= nums[i] <= 10^4). Output: Single integer representing the maximum subarray sum.",
        "hint": "Use Kadane's Algorithm: at each index, decide whether to extend the current subarray or start a new one at nums[i].",
        "starterCode": """import java.util.*;

public class Main {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt();
        int[] nums = new int[n];
        for (int i = 0; i < n; i++) nums[i] = sc.nextInt();

        int cur = nums[0], best = nums[0];
        for (int i = 1; i < n; i++) {
            cur = Math.max(nums[i], cur + nums[i]);
            best = Math.max(best, cur);
        }
        System.out.println(best);
    }
}""",
        "testCases": [
            {"input": "9\n-2 1 -3 4 -1 2 1 -5 4", "expectedOutput": "6"},
            {"input": "1\n1", "expectedOutput": "1"},
            {"input": "5\n5 4 -1 7 8", "expectedOutput": "23"},
        ],
    },
    "reverse-linked-list": {
        "title": "Reverse Linked List",
        "difficulty": "Easy",
        "topic": "Linked List",
        "description": "Given n integers representing a singly linked list, reverse the list and print the reversed elements.",
        "conditions": "Input: First line is n (0 <= n <= 5000), second line is n space-separated integers. Output: Space-separated integers of the reversed list.",
        "hint": "Iterate from the end or use two pointers (prev and curr) to reverse links in-place.",
        "starterCode": """import java.util.*;

public class Main {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt();
        int[] arr = new int[n];
        for (int i = 0; i < n; i++) arr[i] = sc.nextInt();
        StringBuilder sb = new StringBuilder();
        for (int i = n - 1; i >= 0; i--) {
            if (sb.length() > 0) sb.append(" ");
            sb.append(arr[i]);
        }
        System.out.println(sb.toString());
    }
}""",
        "testCases": [
            {"input": "5\n1 2 3 4 5", "expectedOutput": "5 4 3 2 1"},
            {"input": "2\n1 2", "expectedOutput": "2 1"},
        ],
    },
    "binary-search": {
        "title": "Binary Search",
        "difficulty": "Easy",
        "topic": "Binary Search",
        "description": "Given a sorted array of n integers and a target value, return the 0-based index if the target is found, or -1 if not.",
        "conditions": "Input: First line is n (1 <= n <= 10^4), second line is n sorted integers, third line is target. Output: 0-based index or -1. Must run in O(log n) time.",
        "hint": "Maintain left and right pointers and compare nums[mid] with target to halve the search space each step.",
        "starterCode": """import java.util.*;

public class Main {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt();
        int[] nums = new int[n];
        for (int i = 0; i < n; i++) nums[i] = sc.nextInt();
        int target = sc.nextInt();
        int l = 0, r = n - 1;
        while (l <= r) {
            int mid = l + (r - l) / 2;
            if (nums[mid] == target) {
                System.out.println(mid);
                return;
            } else if (nums[mid] < target) l = mid + 1;
            else r = mid - 1;
        }
        System.out.println(-1);
    }
}""",
        "testCases": [
            {"input": "6\n-1 0 3 5 9 12\n9", "expectedOutput": "4"},
            {"input": "6\n-1 0 3 5 9 12\n2", "expectedOutput": "-1"},
        ],
    },
    "best-time-to-buy-and-sell-stock": {
        "title": "Best Time to Buy and Sell Stock",
        "difficulty": "Easy",
        "topic": "Greedy / Arrays",
        "description": "Given an array prices where prices[i] is the price of a stock on day i, find the maximum profit you can achieve from one buy and one sell.",
        "conditions": "Input: First line is n (1 <= n <= 10^5), second line is n space-separated integers. Output: Maximum profit (0 if no profit is possible). You must buy before you sell.",
        "hint": "Track the minimum price seen so far as you scan left to right, and update maxProfit = max(maxProfit, price - minPrice).",
        "starterCode": """import java.util.*;

public class Main {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt();
        int minPrice = Integer.MAX_VALUE;
        int maxProfit = 0;
        for (int i = 0; i < n; i++) {
            int p = sc.nextInt();
            minPrice = Math.min(minPrice, p);
            maxProfit = Math.max(maxProfit, p - minPrice);
        }
        System.out.println(maxProfit);
    }
}""",
        "testCases": [
            {"input": "6\n7 1 5 3 6 4", "expectedOutput": "5"},
            {"input": "5\n7 6 4 3 1", "expectedOutput": "0"},
        ],
    },
    "climbing-stairs": {
        "title": "Climbing Stairs",
        "difficulty": "Easy",
        "topic": "Dynamic Programming",
        "description": "You are climbing a staircase of n steps. Each time you can climb 1 or 2 steps. Find how many distinct ways you can reach the top.",
        "conditions": "Input: Single integer n (1 <= n <= 45). Output: Single integer representing the number of distinct ways.",
        "hint": "The number of ways to reach step n is ways(n-1) + ways(n-2), which follows the Fibonacci sequence.",
        "starterCode": """import java.util.*;

public class Main {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt();
        if (n <= 2) {
            System.out.println(n);
            return;
        }
        int a = 1, b = 2;
        for (int i = 3; i <= n; i++) {
            int c = a + b;
            a = b;
            b = c;
        }
        System.out.println(b);
    }
}""",
        "testCases": [
            {"input": "2", "expectedOutput": "2"},
            {"input": "3", "expectedOutput": "3"},
            {"input": "5", "expectedOutput": "8"},
        ],
    },
}


def slugify(title: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", (title or "").lower())
    return s.strip("-")


def get_default_template(title: str) -> str:
    return f"""import java.util.*;

public class Main {{
    public static void main(String[] args) {{
        Scanner sc = new Scanner(System.in);
        // Write your Java solution for: {title}
        
    }}
}}"""


def enrich_problem(raw: dict) -> dict:
    slug = raw.get("slug") or slugify(raw.get("title", ""))
    platform = raw.get("platform") or "LeetCode"
    known = KNOWN_PROBLEMS.get(slug)

    if known:
        return {
            "id": raw.get("id") or f"{platform.lower()}-{slug}",
            "title": raw.get("title") or known["title"],
            "slug": slug,
            "platform": platform,
            "difficulty": raw.get("difficulty") or known["difficulty"],
            "topic": raw.get("topic") or known["topic"],
            "url": raw.get("url") or "",
            "description": raw.get("description") or known["description"],
            "conditions": raw.get("conditions") or known.get("conditions", ""),
            "hint": raw.get("hint") or known.get("hint", ""),
            "starterCode": get_default_template(raw.get("title") or known["title"]),
            "testCases": raw.get("testCases") or known["testCases"],
            "lastRevisedAt": raw.get("lastRevisedAt"),
            "revisedCount": raw.get("revisedCount", 0),
        }

    title = raw.get("title") or slug.replace("-", " ").title()
    return {
        "id": raw.get("id") or f"{platform.lower()}-{slug}",
        "title": title,
        "slug": slug,
        "platform": platform,
        "difficulty": raw.get("difficulty") or "Medium",
        "topic": raw.get("topic") or "DSA",
        "url": raw.get("url") or "",
        "description": raw.get("description")
        or f'Practice problem "{title}" from {platform}. Read input from stdin and print the expected output to stdout.',
        "conditions": raw.get("conditions") or "Read input from stdin and print the exact expected output to stdout.",
        "hint": raw.get("hint") or "Break the problem down into smaller subproblems and test edge cases.",
        "starterCode": raw.get("starterCode") or get_default_template(title),
        "testCases": raw.get("testCases") or [{"input": "sample", "expectedOutput": "sample"}],
        "lastRevisedAt": raw.get("lastRevisedAt"),
        "revisedCount": raw.get("revisedCount", 0),
    }


def get_starter_bank() -> list:
    bank = []
    for idx, slug in enumerate(KNOWN_PROBLEMS.keys()):
        is_lc = idx % 2 == 0
        bank.append(
            enrich_problem(
                {
                    "slug": slug,
                    "platform": "LeetCode" if is_lc else "GeeksforGeeks",
                    "url": (
                        f"https://leetcode.com/problems/{slug}/"
                        if is_lc
                        else f"https://www.geeksforgeeks.org/problems/{slug}/1"
                    ),
                }
            )
        )
    return bank
