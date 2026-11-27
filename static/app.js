"use strict";

/* ================= утилиты ================= */
const $ = (s, el = document) => el.querySelector(s);
const $$ = (s, el = document) => [...el.querySelectorAll(s)];
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const store = {
  get(k, d) { try { const v = localStorage.getItem("algo." + k); return v === null ? d : JSON.parse(v); } catch (e) { return d; } },
  set(k, v) { try { localStorage.setItem("algo." + k, JSON.stringify(v)); } catch (e) { /* ignore */ } },
};
const fmtTime = (sec) => {
  sec = Math.max(0, Math.floor(sec));
  const h = Math.floor(sec / 3600), m = Math.floor((sec % 3600) / 60), s = sec % 60;
  return (h ? h + ":" + String(m).padStart(2, "0") : m) + ":" + String(s).padStart(2, "0");
};
const plural = (n, one, few, many) => {
  const a = n % 10, b = n % 100;
  if (a === 1 && b !== 11) return one;
  if (a >= 2 && a <= 4 && (b < 10 || b >= 20)) return few;
  return many;
};
const daysAgo = (ts) => {
  const d = Math.floor((Date.now() / 1000 - ts) / 86400);
  if (d <= 0) return "сегодня";
  if (d === 1) return "вчера";
  return `${d} ${plural(d, "день", "дня", "дней")} назад`;
};

async function api(method, url, body, opts = {}) {
  const init = { method, headers: {} , ...opts };
  if (body !== undefined) { init.headers["Content-Type"] = "application/json"; init.body = JSON.stringify(body); }
  let r;
  try {
    r = await fetch(url, init);
  } catch (e) {
    throw new Error("сервер не отвечает — запущен ли python3 algo.py в терминале?");
  }
  let data = null;
  try { data = await r.json(); } catch (e) { /* ignore */ }
  if (!r.ok) throw new Error((data && data.error) || `HTTP ${r.status}`);
  return data;
}

let toastTimer = null;
function toast(msg) {
  const el = $("#toast");
  el.textContent = msg;
  el.hidden = false;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => (el.hidden = true), 2600);
}

/* ================= состояние ================= */
const state = {
  problems: [],
  bySlug: {},
  clockOffset: 0,           // серверное время - локальное, сек
  current: null,            // slug открытой задачи
  detail: null,             // данные открытой задачи
  filters: store.get("filters", { status: "all", diffs: ["Easy", "Medium", "Hard"], q: "" }),
  collapsed: store.get("collapsed", {}),
  tab: "statement",
  running: false,
};
const now = () => Date.now() / 1000 + state.clockOffset;

/* ================= тема ================= */
const THEMES = ["system", "light", "dark"];
const THEME_ICON = { system: "◐", light: "☀", dark: "☾" };
const THEME_NAME = { system: "системная", light: "светлая", dark: "тёмная" };
function applyTheme(t) {
  if (t === "system") delete document.documentElement.dataset.theme;
  else document.documentElement.dataset.theme = t;
  const b = $("#theme-btn");
  b.textContent = THEME_ICON[t];
  b.title = "Тема: " + THEME_NAME[t] + " (нажмите, чтобы сменить)";
}
let theme = store.get("theme", "system");
if (!THEMES.includes(theme)) theme = "system";
applyTheme(theme);
$("#theme-btn").addEventListener("click", () => {
  theme = THEMES[(THEMES.indexOf(theme) + 1) % THEMES.length];
  store.set("theme", theme);
  applyTheme(theme);
});

/* ================= размеры панелей ================= */
const sizes = store.get("sizes", {});
function applySizes() {
  const root = document.documentElement.style;
  if (sizes.sidebar) root.setProperty("--sidebar-w", sizes.sidebar + "px");
  if (sizes.problem) root.setProperty("--problem-w", sizes.problem + "px");
  if (sizes.results) root.setProperty("--results-h", sizes.results + "px");
}
applySizes();
$$(".gutter").forEach((g) => {
  g.addEventListener("mousedown", (e) => {
    e.preventDefault();
    const kind = g.dataset.resize;
    const target = { sidebar: $("#sidebar"), problem: $("#problem-pane"), results: $("#results") }[kind];
    const rect = target.getBoundingClientRect();
    const start = kind === "results" ? e.clientY : e.clientX;
    const base = kind === "results" ? rect.height : rect.width;
    g.classList.add("dragging");
    document.body.classList.add("resizing");
    const move = (ev) => {
      let v;
      if (kind === "results") v = base - (ev.clientY - start);
      else v = base + (ev.clientX - start);
      const lim = { sidebar: [240, 520], problem: [300, window.innerWidth - 700], results: [60, window.innerHeight - 200] }[kind];
      sizes[kind] = Math.round(Math.max(lim[0], Math.min(lim[1], v)));
      applySizes();
      if (editor) editor.refresh();
    };
    const up = () => {
      g.classList.remove("dragging");
      document.body.classList.remove("resizing");
      window.removeEventListener("mousemove", move);
      window.removeEventListener("mouseup", up);
      store.set("sizes", sizes);
      if (editor) editor.refresh();
    };
    window.addEventListener("mousemove", move);
    window.addEventListener("mouseup", up);
  });
});

/* ================= список задач ================= */
async function loadProblems() {
  const data = await api("GET", "/api/problems");
  state.clockOffset = data.now - Date.now() / 1000;
  state.problems = data.problems;
  state.bySlug = Object.fromEntries(data.problems.map((p) => [p.slug, p]));
}

function setProgress(slug, progress) {
  if (state.bySlug[slug]) state.bySlug[slug].progress = progress;
  if (state.detail && state.detail.slug === slug) state.detail.progress = progress;
}

const STATUS_ICON = { solved: "✓", attempted: "●", todo: "○" };
const STATUS_TITLE = { solved: "решена", attempted: "пробовал", todo: "не начата" };

function matchesFilters(p) {
  const f = state.filters;
  if (!f.diffs.includes(p.difficulty)) return false;
  if (f.status !== "all" && p.progress.status !== f.status) return false;
  if (f.q) {
    const q = f.q.toLowerCase().trim();
    if (q && !(p.title.toLowerCase().includes(q) || p.slug.includes(q.replace(/\s+/g, "_")) || String(p.id) === q)) return false;
  }
  return true;
}

function renderSidebar() {
  const solved = state.problems.filter((p) => p.progress.status === "solved").length;
  $("#solved-count").textContent = `${solved}/${state.problems.length}`;
  $("#solved-bar").style.width = (100 * solved / Math.max(1, state.problems.length)) + "%";

  const groups = [];
  for (const p of state.problems) {
    let g = groups[groups.length - 1];
    if (!g || g.topic !== p.topic) groups.push(g = { topic: p.topic, title: p.topic_title, items: [] });
    g.items.push(p);
  }
  const filtering = state.filters.q || state.filters.status !== "all" || state.filters.diffs.length < 3;
  let html = "";
  let shown = 0;
  for (const g of groups) {
    const items = g.items.filter(matchesFilters);
    if (!items.length) continue;
    shown += items.length;
    const done = g.items.filter((p) => p.progress.status === "solved").length;
    const collapsed = !filtering && state.collapsed[g.topic];
    html += `<div class="group${collapsed ? " collapsed" : ""}" data-topic="${g.topic}">
      <button class="group-head" data-topic="${g.topic}"><span class="caret">▾</span>${esc(g.title)}
        <span class="group-count${done === g.items.length ? " done" : ""}">${done}/${g.items.length}</span></button>
      <div class="group-items">` +
      items.map((p) => `<a class="item${p.slug === state.current ? " active" : ""}" href="#/${p.slug}" data-slug="${p.slug}">
          <span class="st st-${p.progress.status}" title="${STATUS_TITLE[p.progress.status]}">${STATUS_ICON[p.progress.status]}</span>
          <span class="item-id">${p.id}</span>
          <span class="item-title" title="${esc(p.title)}">${esc(p.title)}</span>
          <span class="diff diff-${p.difficulty}">${p.difficulty[0]}</span></a>`).join("") +
      `</div></div>`;
  }
  $("#problem-list").innerHTML = html || `<div class="empty-list">Ничего не найдено. Измените фильтры.</div>`;
}

$("#problem-list").addEventListener("click", (e) => {
  const head = e.target.closest(".group-head");
  if (!head) return;
  const t = head.dataset.topic;
  state.collapsed[t] = !state.collapsed[t];
  store.set("collapsed", state.collapsed);
  head.parentElement.classList.toggle("collapsed", state.collapsed[t]);
});

function initFilters() {
  const f = state.filters;
  $("#search").value = f.q || "";
  $$("#status-filter .chip").forEach((c) => c.classList.toggle("on", c.dataset.v === f.status));
  $$("#diff-filter .chip").forEach((c) => c.classList.toggle("on", f.diffs.includes(c.dataset.v)));
  $("#search").addEventListener("input", (e) => { f.q = e.target.value; store.set("filters", f); renderSidebar(); });
  $("#status-filter").addEventListener("click", (e) => {
    const c = e.target.closest(".chip"); if (!c) return;
    f.status = c.dataset.v;
    $$("#status-filter .chip").forEach((x) => x.classList.toggle("on", x === c));
    store.set("filters", f); renderSidebar();
  });
  $("#diff-filter").addEventListener("click", (e) => {
    const c = e.target.closest(".chip"); if (!c) return;
    const v = c.dataset.v;
    f.diffs = f.diffs.includes(v) ? f.diffs.filter((d) => d !== v) : [...f.diffs, v];
    c.classList.toggle("on", f.diffs.includes(v));
    store.set("filters", f); renderSidebar();
  });
}

function nextUnsolved() {
  const list = state.problems;
  const start = state.current ? list.findIndex((p) => p.slug === state.current) + 1 : 0;
  for (let i = 0; i < list.length; i++) {
    const p = list[(start + i) % list.length];
    if (p.progress.status !== "solved" && p.slug !== state.current) return p;
  }
  return null;
}
$("#next-btn").addEventListener("click", () => {
  const p = nextUnsolved();
  if (p) location.hash = "#/" + p.slug; else toast("Все задачи решены!");
});
$("#random-btn").addEventListener("click", () => {
  let pool = state.problems.filter((p) => p.progress.status !== "solved" && p.slug !== state.current);
  if (!pool.length) pool = state.problems.filter((p) => p.slug !== state.current);
  const p = pool[Math.floor(Math.random() * pool.length)];
  location.hash = "#/" + p.slug;
});

/* ================= главная ================= */
function renderHome() {
  const P = state.problems;
  const solved = P.filter((p) => p.progress.status === "solved");
  const attempted = P.filter((p) => p.progress.status === "attempted");
  const times = solved.map((p) => p.progress.best_time).filter((t) => t != null);
  const best = times.length ? Math.min(...times) : null;
  const avg = times.length ? times.reduce((a, b) => a + b, 0) / times.length : null;

  const bar = (label, done, total, href) => `<a class="row-bar" ${href ? `href="${href}"` : ""}>
      <span>${esc(label)}</span><div class="bar"><div class="bar-fill" style="width:${100 * done / Math.max(1, total)}%"></div></div>
      <span class="num">${done}/${total}</span></a>`;

  const diffs = ["Easy", "Medium", "Hard"].map((d) => {
    const all = P.filter((p) => p.difficulty === d);
    return bar(d, all.filter((p) => p.progress.status === "solved").length, all.length);
  }).join("");

  const topics = [];
  for (const p of P) {
    let t = topics[topics.length - 1];
    if (!t || t.topic !== p.topic) topics.push(t = { topic: p.topic, title: p.topic_title, items: [] });
    t.items.push(p);
  }
  const topicBars = topics.map((t) => {
    const first = t.items.find((p) => p.progress.status !== "solved") || t.items[0];
    return bar(t.title, t.items.filter((p) => p.progress.status === "solved").length, t.items.length, "#/" + first.slug);
  }).join("");

  const review = solved.filter((p) => p.progress.solved_at).sort((a, b) => a.progress.solved_at - b.progress.solved_at).slice(0, 5);
  const reviewHtml = review.length
    ? review.map((p) => `<a class="review-item" href="#/${p.slug}"><span class="diff diff-${p.difficulty}">${p.difficulty[0]}</span>
        <span>#${p.id} ${esc(p.title)}</span><span class="when">${daysAgo(p.progress.solved_at)}</span></a>`).join("")
    : `<div class="muted">Здесь появятся давно решённые задачи — их полезно перерешивать.</div>`;

  const next = nextUnsolved();
  $("#home").innerHTML = `<div class="home-inner">
    <h1>Подготовка к алгоритмической секции</h1>
    <p class="lead">75 классических задач Blind 75 на Python: условие, редактор, тесты, подсказки и эталон — всё локально.</p>
    <div class="cards">
      <div class="card"><div class="card-k">Решено</div><div class="card-v">${solved.length}<small> / ${P.length}</small></div></div>
      <div class="card"><div class="card-k">В процессе</div><div class="card-v">${attempted.length}</div></div>
      <div class="card"><div class="card-k">Лучшее время</div><div class="card-v">${best != null ? fmtTime(best) : "—"}</div></div>
      <div class="card"><div class="card-k">Среднее время</div><div class="card-v">${avg != null ? fmtTime(avg) : "—"}</div></div>
    </div>
    <div class="box home-coach"><h2>Наставник · Claude</h2><div id="coach-slot"></div></div>
    <div class="home-grid">
      <div>
        <div class="box"><h2>По темам</h2>${topicBars}</div>
      </div>
      <div>
        ${next ? `<div class="box"><h2>Продолжить</h2>
          <a class="review-item" href="#/${next.slug}"><span class="diff diff-${next.difficulty}">${next.difficulty[0]}</span>
          <span>#${next.id} ${esc(next.title)}</span><span class="when">→</span></a></div>` : ""}
        <div class="box"><h2>По сложности</h2>${diffs}</div>
        <div class="box"><h2>Пора повторить</h2>${reviewHtml}</div>
        <div class="box"><h2>Клавиши</h2><div class="keys">
          <kbd>Ctrl+Enter</kbd><span>запустить тесты</span>
          <kbd>Ctrl+S</kbd><span>сохранить сейчас (сохраняется и автоматически)</span>
          <kbd>Ctrl+/</kbd><span>закомментировать строки</span>
          <kbd>Tab</kbd><span>отступ 4 пробела</span>
        </div><p class="note" style="margin:10px 0 0">Время решения засекается кнопкой «Таймер» и фиксируется при первом успешном прогоне.</p></div>
      </div>
    </div></div>`;
}

/* ================= редактор ================= */
let editor = null;
let solutionView = null;
let saveTimer = null;
let dirty = false;
let loadingCode = false;

function setSaveState(text, err) {
  const el = $("#save-state");
  el.textContent = text;
  el.classList.toggle("err", !!err);
}

function initEditor() {
  editor = CodeMirror($("#editor"), {
    mode: "python",
    lineNumbers: true,
    indentUnit: 4,
    tabSize: 4,
    indentWithTabs: false,
    matchBrackets: true,
    autoCloseBrackets: true,
    styleActiveLine: true,
    viewportMargin: 50,
    extraKeys: {
      "Tab": (cm) => cm.somethingSelected() ? cm.indentSelection("add") : cm.replaceSelection("    ", "end"),
      "Shift-Tab": (cm) => cm.indentSelection("subtract"),
      "Ctrl-/": "toggleComment",
      "Cmd-/": "toggleComment",
      "Backspace": (cm) => {
        // удаление «отступа» целиком, если слева только пробелы
        if (cm.somethingSelected()) return CodeMirror.Pass;
        const cur = cm.getCursor();
        const before = cm.getLine(cur.line).slice(0, cur.ch);
        if (before.length && /^ +$/.test(before)) {
          const n = ((before.length - 1) % 4) + 1;
          cm.replaceRange("", { line: cur.line, ch: cur.ch - n }, cur);
          return;
        }
        return CodeMirror.Pass;
      },
    },
  });
  editor.on("change", () => {
    if (loadingCode) return;
    dirty = true;
    setSaveState("изменено…");
    clearTimeout(saveTimer);
    saveTimer = setTimeout(saveNow, 1000);
  });
}

async function saveNow() {
  clearTimeout(saveTimer);
  if (!dirty || !state.current) return true;
  const slug = state.current;
  const code = editor.getValue();
  dirty = false;
  setSaveState("сохранение…");
  try {
    await api("PUT", `/api/problems/${slug}/code`, { code });
    if (state.current === slug) setSaveState("сохранено");
    return true;
  } catch (e) {
    dirty = true;
    setSaveState("ошибка сохранения: " + e.message, true);
    return false;
  }
}

window.addEventListener("beforeunload", () => {
  if (dirty && state.current) {
    fetch(`/api/problems/${state.current}/code`, {
      method: "PUT", keepalive: true, headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ code: editor.getValue() }),
    });
  }
});

/* ================= задача ================= */
function renderStatement(text) {
  const lines = text.split("\n");
  let html = "", para = [], pre = [];
  // строки абзаца склеиваются пробелом; строка с отступом (пункт списка) начинается с новой строки
  const flushPara = () => {
    const ind = (l) => /^\s/.test(l || "");
    if (para.length) html += `<p>${para.map((l, i) => (!i ? "" : ind(l) || ind(para[i - 1]) ? "<br>" : " ") + esc(l.trim())).join("")}</p>`;
    para = [];
  };
  const flushPre = () => {
    if (pre.length) {
      const min = Math.min(...pre.filter((l) => l.trim()).map((l) => l.match(/^ */)[0].length));
      html += `<pre>${esc(pre.map((l) => l.slice(min)).join("\n").replace(/\n+$/, ""))}</pre>`;
    }
    pre = [];
  };
  for (const line of lines) {
    if (/^ {4}/.test(line)) { flushPara(); pre.push(line); }
    else if (!line.trim()) { if (pre.length) pre.push(""); else flushPara(); }
    else { flushPre(); para.push(line); }
  }
  flushPara(); flushPre();
  return html;
}

function problemMetaHtml(d) {
  const pr = d.progress;
  const status = pr.status === "solved" ? `<span class="pill ok">✓ решена${pr.solves > 1 ? " × " + pr.solves : ""}</span>`
    : pr.status === "attempted" ? `<span class="pill warn">● пробовал</span>` : "";
  return `<h1 class="p-title">${d.id}. ${esc(d.title)}</h1>
    <div class="p-meta">
      <span class="pill diff-${d.difficulty}">${d.difficulty}</span>
      <span class="pill">${esc(d.topic_title)}</span>
      ${status}
      ${pr.best_time != null ? `<span class="pill" title="Лучшее время решения">лучшее время ${fmtTime(pr.best_time)}</span>` : ""}
      ${pr.peeked ? `<span class="pill" title="Эталон был открыт">эталон просмотрен</span>` : ""}
      <a href="${esc(d.url)}" target="_blank" rel="noopener">LeetCode ↗</a>${d.premium ? `<span class="note">(Premium)</span>` : ""}
    </div>`;
}

function updateMeta() {
  const box = $("#statement .p-head");
  if (box && state.detail) box.innerHTML = problemMetaHtml(state.detail);
}

function renderProblemPane() {
  const d = state.detail;
  $("#statement").innerHTML = `<div class="p-head">${problemMetaHtml(d)}</div><div class="statement">${renderStatement(d.statement)}</div>`;
  renderHints();
  renderSolutionLocked();
}

function renderHints() {
  const d = state.detail;
  const opened = d.hints_opened;
  $("#hint-count").textContent = `${opened.length}/${d.hints_total}`;
  let html = opened.map((h, i) => `<div class="hint"><div class="hint-label">Подсказка ${i + 1}</div><div class="hint-text">${esc(h)}</div></div>`).join("");
  if (opened.length < d.hints_total) {
    const n = opened.length + 1;
    html += `<div class="locked"><p>${n === 1 ? "Сначала попробуйте сами. Застряли?" : "Нужна ещё одна? Вторая подсказка почти раскрывает идею."}</p>
      <button class="btn" id="hint-btn">Открыть подсказку ${n} из ${d.hints_total}</button></div>`;
  } else {
    html += `<p class="note">Подсказок больше нет. Если всё ещё не получается — посмотрите эталон во вкладке «Решение».</p>`;
  }
  $("#hints").innerHTML = html;
  const b = $("#hint-btn");
  if (b) b.addEventListener("click", openHint);
}

async function openHint() {
  const d = state.detail;
  const n = d.hints_opened.length + 1;
  try {
    const r = await api("GET", `/api/problems/${d.slug}/hints/${n}`);
    if (state.detail !== d) return;
    d.hints_opened.push(r.hint);
    setProgress(d.slug, r.progress);
    renderHints();
  } catch (e) { toast("Не удалось открыть подсказку: " + e.message); }
}

function renderSolutionLocked() {
  solutionView = null;
  $("#solution").innerHTML = `<div class="locked">
    <p>Эталонное решение с оценкой сложности.<br>Лучше открыть его после своей попытки — или когда совсем застряли.</p>
    <button class="btn" id="solution-btn">Показать эталон</button></div>`;
  $("#solution-btn").addEventListener("click", openSolution);
}

async function openSolution() {
  const d = state.detail;
  if (!confirm("Показать эталонное решение? Отметка «эталон просмотрен» сохранится в прогрессе.")) return;
  try {
    const r = await api("GET", `/api/problems/${d.slug}/solution`);
    if (state.detail !== d) return;
    setProgress(d.slug, r.progress);
    $("#solution").innerHTML = `<p class="note" style="margin-top:0">Эталон: <code>_data/solutions/${d.slug}.py</code></p><div id="solution-code"></div>`;
    solutionView = CodeMirror($("#solution-code"), {
      value: r.code.replace(/\n$/, ""), mode: "python", readOnly: true, lineNumbers: true, viewportMargin: Infinity, cursorBlinkRate: -1,
    });
    updateMeta();
  } catch (e) { toast("Не удалось загрузить эталон: " + e.message); }
}

function switchTab(tab) {
  state.tab = tab;
  $$(".tab").forEach((t) => t.classList.toggle("on", t.dataset.tab === tab));
  $$("[data-panel]").forEach((p) => (p.hidden = p.dataset.panel !== tab));
  $(".tab-body").classList.toggle("chat-mode", tab === "claude");
  if (tab === "solution" && solutionView) solutionView.refresh();
  if (tab === "claude") problemChat.scrollDown(true);
}
$$(".tab").forEach((t) => t.addEventListener("click", () => switchTab(t.dataset.tab)));

async function openProblem(slug) {
  if (state.current && state.current !== slug) await saveNow();
  let d;
  try {
    d = await api("GET", `/api/problems/${slug}`);
  } catch (e) {
    toast("Не удалось открыть задачу: " + e.message);
    location.hash = "#/";
    return;
  }
  state.clockOffset = d.now - Date.now() / 1000;
  state.current = slug;
  state.detail = d;
  setProgress(slug, d.progress);
  store.set("last", slug);
  $("#home").hidden = true;
  $("#workspace").hidden = false;
  document.title = `${d.id}. ${d.title} · Blind 75`;
  $("#file-path").textContent = d.path;
  $("#file-path").title = "Файл решения — его можно открыть и в своём редакторе";
  renderProblemPane();
  switchTab(state.tab === "claude" ? "claude" : "statement");
  problemChat.setKey(slug);
  loadingCode = true;
  editor.setValue(d.code);
  editor.clearHistory();
  loadingCode = false;
  dirty = false;
  setSaveState("");
  editor.refresh();
  const last = state.lastResults && state.lastResults[slug];
  if (last) renderResults(last); else renderResultsEmpty();
  renderTimer();
  renderSidebar();
  const active = $(`.item[data-slug="${slug}"]`);
  if (active) active.scrollIntoView({ block: "nearest" });
  editor.focus();
}

function showHome() {
  state.current = null;
  state.detail = null;
  $("#workspace").hidden = true;
  $("#home").hidden = false;
  document.title = "Blind 75";
  renderHome();
  $("#coach-slot").appendChild(coachChat.root);
  coachChat.setKey("coach");
  renderSidebar();
  renderTimer();
}

/* ================= таймер ================= */
let timerTick = null;
function renderTimer() {
  clearInterval(timerTick);
  const btn = $("#timer-btn");
  const d = state.detail;
  const started = d && d.progress.started_at;
  btn.classList.toggle("running", !!started);
  if (!started) { $("#timer-text").textContent = "Таймер"; btn.title = "Засечь время решения"; return; }
  btn.title = "Остановить таймер";
  const tick = () => ($("#timer-text").textContent = fmtTime(now() - started));
  tick();
  timerTick = setInterval(tick, 1000);
}
$("#timer-btn").addEventListener("click", async () => {
  const d = state.detail;
  if (!d) return;
  const action = d.progress.started_at ? "stop" : "start";
  try {
    const r = await api("POST", `/api/problems/${d.slug}/timer`, { action });
    state.clockOffset = r.now - Date.now() / 1000;
    setProgress(d.slug, r.progress);
    renderTimer();
    if (action === "start") editor.focus();
  } catch (e) { toast("Таймер: " + e.message); }
});

/* ================= запуск и результаты ================= */
state.lastResults = {};

function renderResultsEmpty() {
  $("#results").innerHTML = `<div class="res-empty">Нажмите «Запустить» или <b>Ctrl+Enter</b>, чтобы прогнать тесты. Вывод <code>print</code> тоже появится здесь.</div>`;
}

function renderResults(r) {
  const titles = { ok: "Принято", fail: "Неверный ответ", tle: "Превышено время", crash: "Ошибка выполнения" };
  let html = `<div class="res-head"><span class="res-status ${r.status}">${titles[r.status] || r.status}</span>`;
  if (r.total) html += `<span class="res-sub">${r.passed}/${r.total} ${plural(r.total, "тест", "теста", "тестов")} пройдено · ${Number(r.elapsed).toFixed(r.elapsed < 1 ? 3 : 2)} c</span>`;
  html += `</div>`;
  if (r.status === "ok") {
    html += `<div class="res-solved">Все тесты пройдены${r.solve_time ? ` · время решения <b>${fmtTime(r.solve_time)}</b>` : ""}.
      Сравните с эталоном во вкладке «Решение» — и оцените сложность своего варианта.</div>`;
  }
  if (r.error) html += `<pre class="trace block${r.status === "tle" ? " tle" : ""}">${esc(r.error)}</pre>`;
  for (const f of r.fails || []) {
    html += `<div class="case"><div class="case-head"><b>Тест #${f.n}</b>${esc(f.desc)}</div>`;
    if (f.got === null && f.error) html += `<pre class="trace">${esc(f.error)}</pre>`;
    else {
      html += `<div class="case-body"><span class="k">ожидалось</span><span class="v exp">${esc(f.expected)}</span>
        <span class="k">получено</span><span class="v got">${esc(f.got)}</span>
        ${f.error ? `<span class="k">ошибка</span><span class="v">${esc(f.error)}</span>` : ""}</div>`;
    }
    html += `</div>`;
  }
  if (r.stdout) html += `<div class="out-label">Вывод (stdout)</div><pre class="stdout">${esc(r.stdout)}</pre>`;
  $("#results").innerHTML = html;
  $("#results").scrollTop = 0;
}

async function runTests() {
  const d = state.detail;
  if (!d || state.running) return;
  state.running = true;
  const btn = $("#run-btn");
  btn.disabled = true;
  clearTimeout(saveTimer);
  const code = editor.getValue();
  dirty = false;
  $("#results").innerHTML = `<div class="res-empty"><span class="spinner"></span>Тесты выполняются… (лимит 10 c)</div>`;
  try {
    const r = await api("POST", `/api/problems/${d.slug}/run`, { code });
    if (state.current === d.slug) setSaveState("сохранено");
    state.lastResults[d.slug] = r;
    const wasSolved = state.bySlug[d.slug].progress.status === "solved";
    setProgress(d.slug, r.progress);
    if (state.current === d.slug) {
      renderResults(r);
      updateMeta();
      renderTimer();
    }
    renderSidebar();
    if (r.status === "ok" && !wasSolved) toast(`Задача #${d.id} решена! Решено: ${state.problems.filter((p) => p.progress.status === "solved").length}/75`);
  } catch (e) {
    dirty = true;
    $("#results").innerHTML = `<pre class="trace block">${esc("Не удалось запустить тесты: " + e.message)}</pre>`;
  } finally {
    state.running = false;
    btn.disabled = false;
  }
}
$("#run-btn").addEventListener("click", runTests);

$("#reset-btn").addEventListener("click", async () => {
  const d = state.detail;
  if (!d) return;
  if (!confirm("Сбросить код к исходной заглушке? Текущая версия сохранится в .attempts/.")) return;
  try {
    clearTimeout(saveTimer);
    dirty = false;
    const r = await api("POST", `/api/problems/${d.slug}/reset`, {});
    loadingCode = true;
    editor.setValue(r.code);
    loadingCode = false;
    setSaveState(r.backup ? "сброшено, копия: " + r.backup : "сброшено");
    delete state.lastResults[d.slug];
    renderResultsEmpty();
    editor.focus();
  } catch (e) { toast("Не удалось сбросить: " + e.message); }
});

document.addEventListener("keydown", (e) => {
  if ((e.ctrlKey || e.metaKey) && e.key === "Enter") { e.preventDefault(); runTests(); }
  else if ((e.ctrlKey || e.metaKey) && (e.key === "s" || e.key === "ы")) { e.preventDefault(); saveNow(); }
});

/* ================= роутинг ================= */
async function route() {
  const m = location.hash.match(/^#\/([a-z0-9_]+)$/);
  if (m && state.bySlug[m[1]]) {
    if (m[1] !== state.current) await openProblem(m[1]);
  } else {
    if (state.current) await saveNow();
    showHome();
  }
}
window.addEventListener("hashchange", route);

/* ================= Claude ================= */
let problemChat = null;
let coachChat = null;
function initChats() {
  problemChat = new Chat($("#claude-panel"), {
    placeholder: "Спросите интервьюера…",
    intro: `<b>Claude — ваш интервьюер по этой задаче.</b><br>Он видит условие, ваш текущий код и результат последнего
      запуска тестов, но не правит файлы и не выдаёт решение, пока вы явно не попросите.
      Начните с кнопки ниже или задайте вопрос.`,
    actions: [
      ["Подсказка", "Дай следующую подсказку — минимальную, чтобы я сдвинулся дальше. Решение не раскрывай."],
      ["Ревью кода", "Сделай ревью моего текущего кода как интервьюер."],
      ["Почему падает?", "Тесты не проходят. Помоги понять почему — укажи кейс или место, но не исправляй код за меня."],
      ["Объясни условие", "Объясни условие простыми словами и разбери пример, не подсказывая решение."],
      ["Мок-интервью", "Проведи со мной мок-интервью по этой задаче. Начинай."],
    ],
    getCode: (key) => (key === state.current && editor ? editor.getValue() : null),
  });
  coachChat = new Chat(document.createElement("div"), {
    placeholder: "Спросите наставника… например: «у меня час, что порешать?»",
    intro: `<b>Наставник ведёт подготовку целиком.</b><br>Видит ваш прогресс по всем 75 задачам: подскажет, что решать
      сегодня, что пора повторить и какие темы проседают, или проведёт мок-интервью.`,
    actions: [
      ["План на сегодня", "Составь план занятия на сегодня (примерно 1–1,5 часа)."],
      ["Что повторить", "Какие задачи мне стоит повторить сейчас и почему?"],
      ["Слабые места", "Оцени мой прогресс: сильные и слабые темы, что подтянуть в первую очередь."],
      ["Мок-интервью", "Проведи со мной мок-интервью по подходящей нерешённой задаче."],
    ],
  });
}

(async function main() {
  initFilters();
  initEditor();
  initChats();
  try {
    await loadProblems();
  } catch (e) {
    $("#home").innerHTML = `<div class="home-inner"><h1>Сервер недоступен</h1><p class="lead">Запустите <code>python3 algo.py</code> и обновите страницу. (${esc(e.message)})</p></div>`;
    return;
  }
  renderSidebar();
  await route();
})();
