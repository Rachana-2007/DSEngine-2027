# DSAEngine

A daily DSA revision web application built with **Python (Flask)** and **HTML/CSS/JavaScript** that syncs answered/submitted problems from **LeetCode** and **GeeksforGeeks**, serves **5 daily revision questions**, compiles and executes **Java** solutions against test cases, and tracks daily login streaks.

---

## Features

- **3 User Profiles**: Separate accounts for **Jyothi**, **Fazeela**, and **Rachana**, each with their own connected platforms, problem bank, daily 5 queue, and streak.
- **LeetCode & GeeksforGeeks Sync**: Connect your public LeetCode and GeeksforGeeks usernames to pull your solved/submitted questions.
- **Daily 5 Revision + Shuffle**: Automatically picks 5 least-recently-revised questions each day, with a **Shuffle** button to pick a fresh set of 5 anytime.
- **All Answered Questions**: Dedicated tab to browse, filter (`All`, `LeetCode`, `GeeksforGeeks`), and search all synced questions by name or number.
- **Java Compiler & Test Runner**: Write Java solutions in `Main.java` (without pre-filled solution code), run against test cases using `javac` & `java`, and view per-case pass/fail results, output, and execution time.
- **Problem Descriptions, Conditions & Hints**: Each question includes its problem statement, input/output conditions, and a toggleable hint.
- **Streak System**: Tracks current streak, longest streak, and total problem bank count.
- **Theme Settings**: Minimal black-and-white UI with a Settings modal to customize the 3rd accent color (Barbie Pink, Red, Cyan, Blue, Green, Violet).

---

## Allocated Profiles

| Profile | Username | Password |
| :--- | :--- | :--- |
| **Jyothi** | `jyothi` | `jyothi@123` |
| **Fazeela** | `fazeela` | `fazeela@123` |
| **Rachana** | `rachana` | `rachana@123` |

---

## Prerequisites

- **Python 3.10+**
- **Java JDK** (`javac` and `java` available in `PATH`)

---

## Local Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/Rachana-2007/DSEngine-2027.git
   cd DSEngine-2027
   ```

2. **Install Python dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**
   ```bash
   python app.py
   ```

4. **Open in browser**
   Visit [http://127.0.0.1:5000](http://127.0.0.1:5000)

---

## Docker Setup

```bash
docker build -t dsaengine .
docker run -p 5000:5000 dsaengine
```

---

## Project Structure

```text
├── app.py                     # Flask server & REST API endpoints
├── backend/
│   ├── store.py               # User profiles, streaks, and daily 5 engine
│   ├── platform_sync.py       # LeetCode & GeeksforGeeks API sync
│   ├── java_runner.py         # javac/java compiler and test case runner
│   └── test_case_bank.py      # Problem descriptions, conditions, hints & test cases
├── public/
│   ├── index.html             # Main UI
│   ├── styles.css             # Minimal black & white + customizable accent theme
│   ├── app.js                 # Frontend logic
│   └── logo.png               # DSAEngine logo & favicon
├── Dockerfile                 # Python + OpenJDK container setup
└── requirements.txt           # Python dependencies
```
