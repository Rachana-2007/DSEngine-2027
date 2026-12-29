let authToken = localStorage.getItem("mydsa_token") || "";
let currentUser = null;
let selectedProblemId = null;
let allPlatformFilter = "ALL";

// DOM Elements
const loginView = document.getElementById("login-view");
const appView = document.getElementById("app-view");
const loginForm = document.getElementById("login-form");
const loginError = document.getElementById("login-error");
const usernameInput = document.getElementById("username");
const passwordInput = document.getElementById("password");

const userBadge = document.getElementById("user-badge");
const streakCurrent = document.getElementById("streak-current");
const streakLongest = document.getElementById("streak-longest");
const bankCount = document.getElementById("bank-count");
const dailyProgressText = document.getElementById("daily-progress-text");
const dailyProgressFill = document.getElementById("daily-progress-fill");
const dailyList = document.getElementById("daily-list");
const syncStatusBox = document.getElementById("sync-status-box");

const probPlatform = document.getElementById("prob-platform");
const probDifficulty = document.getElementById("prob-difficulty");
const probTopic = document.getElementById("prob-topic");
const probTitle = document.getElementById("prob-title");
const probDesc = document.getElementById("prob-desc");
const probConditions = document.getElementById("prob-conditions");
const probHint = document.getElementById("prob-hint");
const toggleHintBtn = document.getElementById("toggle-hint-btn");
const probLink = document.getElementById("prob-link");

const javaEditor = document.getElementById("java-editor");
const execSummary = document.getElementById("exec-summary");
const compileErrorBox = document.getElementById("compile-error-box");
const testCasesList = document.getElementById("test-cases-list");

const dailyView = document.getElementById("daily-view");
const allView = document.getElementById("all-view");
const tabDaily = document.getElementById("tab-daily");
const tabAll = document.getElementById("tab-all");
const allTableBody = document.getElementById("all-table-body");
const allSearchInput = document.getElementById("all-search");

const platformsModal = document.getElementById("platforms-modal");
const settingsModal = document.getElementById("settings-modal");
const platformsForm = document.getElementById("platforms-form");
const lcUsernameInput = document.getElementById("lc-username");
const gfgUsernameInput = document.getElementById("gfg-username");

async function apiFetch(url, options = {}) {
  const headers = { "Content-Type": "application/json", ...(options.headers || {}) };
  if (authToken) headers["Authorization"] = `Bearer ${authToken}`;
  const res = await fetch(url, { ...options, headers });
  const data = await res.json();
  if (!res.ok) throw new Error(data.error || "Request failed");
  return data;
}

// Quick-fill profile buttons
document.querySelectorAll(".pill-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    usernameInput.value = btn.dataset.user;
    passwordInput.value = btn.dataset.pass;
  });
});

loginForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  loginError.classList.add("hidden");
  try {
    const data = await apiFetch("/api/login", {
      method: "POST",
      body: JSON.stringify({
        username: usernameInput.value.trim(),
        password: passwordInput.value,
      }),
    });
    authToken = data.token;
    localStorage.setItem("mydsa_token", authToken);
    currentUser = data.user;
    showDashboard();
  } catch (err) {
    loginError.textContent = err.message;
    loginError.classList.remove("hidden");
  }
});

document.getElementById("logout-btn").addEventListener("click", () => {
  authToken = "";
  currentUser = null;
  selectedProblemId = null;
  localStorage.removeItem("mydsa_token");
  settingsModal.classList.add("hidden");
  appView.classList.add("hidden");
  loginView.classList.remove("hidden");
});

// Settings Modal & 3rd Accent Color Theme
const THEMES = {
  pink: { color: "#ec4899", soft: "#fdf2f8", border: "#fbcfe8" },
  red: { color: "#ef4444", soft: "#fef2f2", border: "#fecaca" },
  cyan: { color: "#06b6d4", soft: "#ecfeff", border: "#a5f3fc" },
  blue: { color: "#2563eb", soft: "#eff6ff", border: "#bfdbfe" },
  green: { color: "#16a34a", soft: "#f0fdf4", border: "#bbf7d0" },
  violet: { color: "#8b5cf6", soft: "#f5f3ff", border: "#ddd6fe" },
};

function applyTheme(name) {
  const t = THEMES[name] || THEMES.pink;
  document.documentElement.style.setProperty("--pink", t.color);
  document.documentElement.style.setProperty("--pink-soft", t.soft);
  document.documentElement.style.setProperty("--pink-border", t.border);
  localStorage.setItem("dsaengine_theme", name);
  document.querySelectorAll(".swatch-btn").forEach((b) => {
    b.classList.toggle("active", b.dataset.theme === name);
  });
}

applyTheme(localStorage.getItem("dsaengine_theme") || "pink");

document.getElementById("open-settings-btn").addEventListener("click", () => {
  settingsModal.classList.remove("hidden");
});

document.getElementById("close-settings-btn").addEventListener("click", () => {
  settingsModal.classList.add("hidden");
});

document.querySelectorAll(".swatch-btn").forEach((btn) => {
  btn.addEventListener("click", () => applyTheme(btn.dataset.theme));
});

function showDashboard() {
  loginView.classList.add("hidden");
  appView.classList.remove("hidden");
  renderUserState();
}

function renderUserState() {
  if (!currentUser) return;
  userBadge.textContent = currentUser.displayName;
  streakCurrent.textContent = currentUser.streak.current;
  streakLongest.textContent = currentUser.streak.longest;
  bankCount.textContent = currentUser.totalBankCount;

  const daily = currentUser.dailyProblems || [];
  const doneCount = daily.filter((p) => p.completedToday).length;
  dailyProgressText.textContent = `${doneCount} / ${daily.length}`;
  dailyProgressFill.style.width = daily.length ? `${(doneCount / daily.length) * 100}%` : "0%";

  if (!selectedProblemId && daily.length > 0) {
    selectedProblemId = daily[0].id;
  }

  dailyList.innerHTML = "";
  daily.forEach((prob, idx) => {
    const div = document.createElement("div");
    div.className = `daily-item ${prob.id === selectedProblemId ? "active" : ""}`;
    div.innerHTML = `
      <div class="daily-item-top">
        <span>#${idx + 1} • ${prob.platform}</span>
        <span class="${prob.completedToday ? "status-done" : ""}">${prob.completedToday ? "Revised" : prob.difficulty}</span>
      </div>
      <div class="daily-item-title">${prob.title}</div>
    `;
    div.addEventListener("click", () => {
      selectedProblemId = prob.id;
      renderUserState();
      renderSelectedProblem();
    });
    dailyList.appendChild(div);
  });

  renderSelectedProblem();
}

function getSelectedProblem() {
  if (!currentUser) return null;
  const inDaily = (currentUser.dailyProblems || []).find((p) => p.id === selectedProblemId);
  if (inDaily) return inDaily;
  return (currentUser.allProblems || []).find((p) => p.id === selectedProblemId) || null;
}

function renderSelectedProblem() {
  const prob = getSelectedProblem();
  if (!prob) return;

  probPlatform.textContent = prob.platform;
  probDifficulty.textContent = prob.difficulty;
  probTopic.textContent = prob.topic || "DSA";
  probTitle.textContent = prob.title;
  probDesc.textContent = prob.description;
  probConditions.textContent = prob.conditions ? `Conditions: ${prob.conditions}` : "";
  probHint.textContent = prob.hint ? `Hint: ${prob.hint}` : "";
  probHint.classList.add("hidden");
  toggleHintBtn.textContent = "Show Hint";

  if (prob.url) {
    probLink.href = prob.url;
    probLink.classList.remove("hidden");
  } else {
    probLink.classList.add("hidden");
  }

  javaEditor.value = prob.starterCode || "";
  execSummary.textContent = "";
  compileErrorBox.classList.add("hidden");
  renderTestCases(prob.testCases || [], null);
}

function renderTestCases(testCases, execResults) {
  testCasesList.innerHTML = "";
  testCases.forEach((tc, idx) => {
    const res = execResults ? execResults[idx] : null;
    const statusClass = res ? (res.passed ? "pass" : "fail") : "";
    const statusText = res
      ? res.passed
        ? `Passed (${res.timeMs} ms)`
        : `Failed (${res.timeMs} ms)`
      : "Not run yet";

    const card = document.createElement("div");
    card.className = `tc-card ${statusClass}`;
    card.innerHTML = `
      <div class="tc-header">
        <span>Test Case #${idx + 1}</span>
        <span>${statusText}</span>
      </div>
      <div class="tc-grid">
        <div class="tc-box"><div class="tc-label">Input</div>${escapeHtml(tc.input)}</div>
        <div class="tc-box"><div class="tc-label">Expected Output</div>${escapeHtml(tc.expectedOutput)}</div>
        ${res ? `<div class="tc-box"><div class="tc-label">Your Output</div>${escapeHtml(res.actualOutput || res.stderr || "(empty)")}</div>` : ""}
      </div>
    `;
    testCasesList.appendChild(card);
  });
}

function escapeHtml(str) {
  return String(str || "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;");
}

// Toggle Hint
toggleHintBtn.addEventListener("click", () => {
  const isHidden = probHint.classList.toggle("hidden");
  toggleHintBtn.textContent = isHidden ? "Show Hint" : "Hide Hint";
});

// Tab support in Java editor
javaEditor.addEventListener("keydown", (e) => {
  if (e.key === "Tab") {
    e.preventDefault();
    const start = javaEditor.selectionStart;
    const end = javaEditor.selectionEnd;
    javaEditor.value = javaEditor.value.substring(0, start) + "    " + javaEditor.value.substring(end);
    javaEditor.selectionStart = javaEditor.selectionEnd = start + 4;
  }
});

document.getElementById("reset-code-btn").addEventListener("click", () => {
  const prob = getSelectedProblem();
  if (prob) javaEditor.value = prob.starterCode || "";
});

document.getElementById("run-java-btn").addEventListener("click", async () => {
  const prob = getSelectedProblem();
  if (!prob) return;

  execSummary.textContent = "Compiling & running Java...";
  compileErrorBox.classList.add("hidden");

  try {
    const data = await apiFetch("/api/run-java", {
      method: "POST",
      body: JSON.stringify({
        problemId: prob.id,
        code: javaEditor.value,
        testCases: prob.testCases,
      }),
    });

    const ex = data.execution;
    currentUser = data.user;

    if (!ex.compiled) {
      execSummary.textContent = "Compilation Error";
      compileErrorBox.textContent = ex.compileError;
      compileErrorBox.classList.remove("hidden");
      renderTestCases(prob.testCases, null);
      return;
    }

    const passedCount = ex.results.filter((r) => r.passed).length;
    execSummary.textContent = ex.allPassed
      ? `All ${passedCount}/${ex.results.length} Passed. Marked as Revised.`
      : `${passedCount}/${ex.results.length} Test Cases Passed`;

    renderUserState();
    renderTestCases(prob.testCases, ex.results);
  } catch (err) {
    execSummary.textContent = `Error: ${err.message}`;
  }
});

document.getElementById("mark-revised-btn").addEventListener("click", async () => {
  const prob = getSelectedProblem();
  if (!prob) return;
  const data = await apiFetch("/api/mark-revised", {
    method: "POST",
    body: JSON.stringify({ problemId: prob.id }),
  });
  currentUser = data.user;
  renderUserState();
});

// Platforms Modal
document.getElementById("open-platforms-btn").addEventListener("click", () => {
  if (!currentUser) return;
  lcUsernameInput.value = currentUser.platforms.leetcode || "";
  gfgUsernameInput.value = currentUser.platforms.geeksforgeeks || "";
  platformsModal.classList.remove("hidden");
});

document.getElementById("close-platforms-btn").addEventListener("click", () => {
  platformsModal.classList.add("hidden");
});

platformsForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  const submitBtn = platformsForm.querySelector('button[type="submit"]');
  const origHtml = submitBtn.innerHTML;
  submitBtn.disabled = true;
  submitBtn.innerHTML = `<span class="spinner"></span> Syncing...`;

  try {
    const data = await apiFetch("/api/platforms", {
      method: "POST",
      body: JSON.stringify({
        leetcode: lcUsernameInput.value.trim(),
        geeksforgeeks: gfgUsernameInput.value.trim(),
      }),
    });
    currentUser = data.user;
    platformsModal.classList.add("hidden");
    syncStatusBox.innerHTML = `<span class="sync-success">✓ Syncing successful!</span> ${escapeHtml(data.messages.join(" | "))} (+${data.addedCount} new)`;
    syncStatusBox.classList.remove("hidden");
    renderUserState();
  } catch (err) {
    syncStatusBox.textContent = `Sync error: ${err.message}`;
    syncStatusBox.classList.remove("hidden");
  } finally {
    submitBtn.disabled = false;
    submitBtn.innerHTML = origHtml;
  }
});

document.getElementById("sync-now-btn").addEventListener("click", async () => {
  const syncBtn = document.getElementById("sync-now-btn");
  const origHtml = syncBtn.innerHTML;
  syncBtn.disabled = true;
  syncBtn.innerHTML = `<span class="spinner spinner-dark"></span> Syncing...`;
  syncStatusBox.textContent = "Syncing LeetCode & GeeksforGeeks...";
  syncStatusBox.classList.remove("hidden");

  try {
    const data = await apiFetch("/api/sync", { method: "POST" });
    currentUser = data.user;
    syncStatusBox.innerHTML = `<span class="sync-success">✓ Syncing successful!</span> ${escapeHtml(data.messages.join(" | "))} (+${data.addedCount} new)`;
    renderUserState();
  } catch (err) {
    syncStatusBox.textContent = `Sync error: ${err.message}`;
  } finally {
    syncBtn.disabled = false;
    syncBtn.innerHTML = origHtml;
  }
});

// Subnav tabs
tabDaily.addEventListener("click", () => {
  tabDaily.classList.add("active");
  tabAll.classList.remove("active");
  dailyView.classList.remove("hidden");
  allView.classList.add("hidden");
});

tabAll.addEventListener("click", () => {
  tabAll.classList.add("active");
  tabDaily.classList.remove("active");
  allView.classList.remove("hidden");
  dailyView.classList.add("hidden");
  renderAllQuestions();
});

// Shuffle Daily 5
document.getElementById("shuffle-daily-btn").addEventListener("click", async () => {
  const data = await apiFetch("/api/shuffle-daily", { method: "POST" });
  currentUser = data.user;
  selectedProblemId = currentUser.dailyProblems[0]?.id || null;
  renderUserState();
});

// Filter & Search in All Questions
document.querySelectorAll(".filter-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".filter-btn").forEach((b) => {
      b.classList.remove("btn-primary", "active");
      b.classList.add("btn-secondary");
    });
    btn.classList.remove("btn-secondary");
    btn.classList.add("btn-primary", "active");
    allPlatformFilter = btn.dataset.platform;
    renderAllQuestions();
  });
});

allSearchInput.addEventListener("input", renderAllQuestions);

function renderAllQuestions() {
  if (!currentUser) return;
  const q = (allSearchInput.value || "").trim().toLowerCase();
  const list = (currentUser.allProblems || []).filter((p, idx) => {
    const matchPlatform = allPlatformFilter === "ALL" || p.platform === allPlatformFilter;
    const matchQuery =
      !q ||
      p.title.toLowerCase().includes(q) ||
      String(idx + 1) === q ||
      (p.slug || "").toLowerCase().includes(q);
    return matchPlatform && matchQuery;
  });

  allTableBody.innerHTML = "";
  list.forEach((p, idx) => {
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td><strong>#${idx + 1}</strong></td>
      <td><strong>${escapeHtml(p.title)}</strong></td>
      <td><span class="tag tag-platform">${escapeHtml(p.platform)}</span></td>
      <td><span class="tag tag-diff">${escapeHtml(p.difficulty)}</span></td>
      <td>${p.revisedCount || 0}x</td>
      <td><button class="btn btn-sm btn-primary practice-btn">Practice</button></td>
    `;
    tr.querySelector(".practice-btn").addEventListener("click", () => {
      selectedProblemId = p.id;
      tabDaily.click();
      renderUserState();
      renderSelectedProblem();
    });
    allTableBody.appendChild(tr);
  });
}

// Auto-login if token exists
(async function init() {
  if (!authToken) return;
  try {
    const data = await apiFetch("/api/me");
    currentUser = data.user;
    showDashboard();
  } catch {
    localStorage.removeItem("mydsa_token");
    authToken = "";
  }
})();
