// Front-end logic: talks to the Flask API with fetch() and updates the page.
const $ = (id) => document.getElementById(id);
let current = null; // the session currently shown

const SAMPLE = `Photosynthesis is the process plants use to turn light energy into chemical energy stored in glucose. It takes place mainly in the chloroplasts of leaf cells, which contain the green pigment chlorophyll. The overall equation is: 6 CO2 + 6 H2O + light energy -> C6H12O6 + 6 O2.
Photosynthesis has two stages. The light-dependent reactions happen in the thylakoid membranes; they split water, release oxygen, and produce ATP and NADPH. The Calvin cycle (light-independent reactions) happens in the stroma; it uses ATP and NADPH to fix carbon dioxide into sugar. The enzyme RuBisCO captures CO2 during the Calvin cycle.
Factors that affect the rate of photosynthesis include light intensity, carbon dioxide concentration, and temperature.`;

function esc(s) {
  return String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

async function api(url, options = {}) {
  const res = await fetch(url, { headers: { "Content-Type": "application/json" }, ...options });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.error || `Request failed (${res.status})`);
  return data;
}

function setStatus(msg, isError = false) {
  $("status").textContent = msg;
  $("status").className = "status" + (isError ? " error" : "");
}

// ---------- Saved sessions (retrieve from database) ----------
async function loadSessions() {
  const list = $("session-list");
  try {
    const sessions = await api("/api/sessions");
    if (!sessions.length) {
      list.innerHTML = '<li class="hint">No saved sessions yet.</li>';
      return;
    }
    list.innerHTML = sessions.map((s) => `
      <li class="item ${current && current.id === s.id ? "active" : ""}" data-id="${s.id}">
        <div class="t">${esc(s.title)}</div>
        <div class="m">${esc(s.created_at)} · ${s.num_questions} question${s.num_questions === 1 ? "" : "s"} ·
          ${s.num_attempts ? `best ${s.best_pct}% (${s.num_attempts} tries)` : "not practiced yet"}</div>
      </li>`).join("");
    list.querySelectorAll("li.item").forEach((li) =>
      li.addEventListener("click", () => openSession(li.dataset.id)));
  } catch (e) {
    list.innerHTML = `<li class="hint">Could not load sessions: ${esc(e.message)}</li>`;
  }
}

async function openSession(id) {
  try {
    showSession(await api(`/api/sessions/${id}`));
  } catch (e) {
    alert(e.message);
  }
}

// ---------- Show a quiz ----------
function showSession(s) {
  current = s;
  $("empty").hidden = true;
  $("quiz").hidden = false;
  $("quiz-title").textContent = s.title;
  $("quiz-meta").innerHTML = `Created ${esc(s.created_at)} <span class="badge">AI: ${esc(s.ai_source)}</span>`;
  $("quiz-notes").textContent = s.notes;
  $("quiz-form").innerHTML = s.questions.map((q, i) => `
    <div class="q" data-qid="${q.id}" data-answer="${q.answer}">
      <p>${i + 1}. ${esc(q.question)}</p>
      ${q.choices.map((c, j) => `
        <label><input type="radio" name="q${q.id}" value="${j}"> ${esc(c)}</label>`).join("")}
      <div class="explain">💡 ${esc(q.explanation)}</div>
    </div>`).join("");
  $("score").textContent = "";
  $("check-btn").hidden = false;
  $("retry-btn").hidden = true;
  renderAttempts(s.attempts);
  loadSessions();
  $("results").scrollIntoView({ behavior: "smooth", block: "start" });
}

function renderAttempts(attempts) {
  $("attempts").innerHTML = attempts.length
    ? attempts.map((a) => `<li>${esc(a.taken_at)} — ${a.score}/${a.total}</li>`).join("")
    : '<li class="hint">No attempts yet.</li>';
}

// ---------- Generate (input -> AI -> DB -> display) ----------
$("gen-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const btn = $("gen-btn");
  btn.disabled = true;
  setStatus("⏳ AI is reading your notes and writing questions…");
  try {
    const session = await api("/api/generate", {
      method: "POST",
      body: JSON.stringify({ title: $("title").value, notes: $("notes").value, num_questions: $("num").value }),
    });
    setStatus(`✅ Saved ${session.questions.length} questions to the database.`);
    showSession(session);
  } catch (err) {
    setStatus("⚠️ " + err.message, true);
  } finally {
    btn.disabled = false;
  }
});

$("sample-btn").addEventListener("click", () => {
  $("title").value = "Biology – Photosynthesis";
  $("notes").value = SAMPLE;
});

// ---------- Check answers and save the attempt ----------
$("check-btn").addEventListener("click", async (e) => {
  e.preventDefault();
  const btn = $("check-btn");
  if (btn.disabled) return; // ignore double-clicks while the attempt is being saved
  const answers = {};
  document.querySelectorAll(".q").forEach((div) => {
    const picked = div.querySelector("input:checked");
    if (picked) answers[div.dataset.qid] = picked.value;
  });
  btn.disabled = true;
  try {
    const r = await api(`/api/sessions/${current.id}/attempts`, { method: "POST", body: JSON.stringify({ answers }) });
    // Only reveal answers and lock the quiz once the attempt was saved successfully.
    document.querySelectorAll(".q").forEach((div) => {
      const correct = div.dataset.answer;
      div.classList.add("checked");
      div.querySelectorAll("label").forEach((label) => {
        const input = label.querySelector("input");
        input.disabled = true;
        if (input.value === correct) label.classList.add("correct");
        else if (input.checked) label.classList.add("wrong");
      });
    });
    $("score").textContent = `Score: ${r.score} / ${r.total}`;
    btn.hidden = true;
    $("retry-btn").hidden = false;
    const fresh = await api(`/api/sessions/${current.id}`);
    renderAttempts(fresh.attempts);
    loadSessions();
  } catch (err) {
    alert("Could not save your attempt: " + err.message);
  } finally {
    btn.disabled = false;
  }
});

$("retry-btn").addEventListener("click", (e) => {
  e.preventDefault();
  openSession(current.id);
});

$("delete-btn").addEventListener("click", async () => {
  if (!current || !confirm(`Delete "${current.title}" and its practice history?`)) return;
  try {
    await api(`/api/sessions/${current.id}`, { method: "DELETE" });
  } catch (err) {
    alert("Could not delete the session: " + err.message);
    return;
  }
  current = null;
  $("quiz").hidden = true;
  $("empty").hidden = false;
  loadSessions();
});

loadSessions();
