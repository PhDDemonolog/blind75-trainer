"use strict";
/* Чат с Claude (интервьюер по задаче и наставник на главной). Использует $, esc, api, toast из app.js. */

/* ---------- мини-Markdown: абзацы, списки, заголовки, ```код```, `код`, **жирный**, *курсив* ---------- */
function mdInline(s) {
  return s.split(/(`[^`]+`)/).map((part) => {
    if (part.length > 1 && part.startsWith("`") && part.endsWith("`")) return `<code>${esc(part.slice(1, -1))}</code>`;
    return esc(part)
      .replace(/\*\*(.+?)\*\*/g, "<b>$1</b>")
      .replace(/(^|[^*\w])\*(?=\S)(.+?)\*(?!\w)/g, "$1<i>$2</i>")
      .replace(/(^|[\s(«>])#(\d{1,2})(?!\d)/g, (m, pre, n) => {
        const p = typeof state !== "undefined" && state.problems.find((x) => x.id === +n);
        return p ? `${pre}<a href="#/${p.slug}" title="${esc(p.title)}">#${n}</a>` : m;
      });
  }).join("");
}

function md(src) {
  const out = [];
  const lines = String(src).replace(/\r/g, "").split("\n");
  let para = [];
  let list = null;
  const flushPara = () => { if (para.length) { out.push(`<p>${para.map(mdInline).join("<br>")}</p>`); para = []; } };
  const flushList = () => {
    if (list) { out.push(`<${list.type}>${list.items.map((x) => `<li>${mdInline(x)}</li>`).join("")}</${list.type}>`); list = null; }
  };
  for (let i = 0; i < lines.length; i++) {
    const l = lines[i];
    if (/^\s*```/.test(l)) {
      flushPara(); flushList();
      const buf = [];
      for (i++; i < lines.length && !/^\s*```/.test(lines[i]); i++) buf.push(lines[i]);
      out.push(`<pre class="md-code"><code>${esc(buf.join("\n"))}</code></pre>`);
      continue;
    }
    const h = l.match(/^\s*#{1,6}\s+(.*)/);
    if (h) { flushPara(); flushList(); out.push(`<h4>${mdInline(h[1])}</h4>`); continue; }
    const li = l.match(/^\s*([-*•]|\d+[.)])\s+(.*)/);
    if (li) {
      flushPara();
      const type = /\d/.test(li[1]) ? "ol" : "ul";
      if (!list || list.type !== type) { flushList(); list = { type, items: [] }; }
      list.items.push(li[2]);
      continue;
    }
    if (!l.trim()) { flushPara(); flushList(); continue; }
    if (list && /^\s{2,}\S/.test(l)) { list.items[list.items.length - 1] += " " + l.trim(); continue; }
    flushList();
    para.push(l.trim());
  }
  flushPara(); flushList();
  return out.join("");
}

/* ---------- компонент чата ---------- */
const SEND_ICON = `<svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12h15M13 6l6 6-6 6"/></svg>`;

class Chat {
  /**
   * @param {HTMLElement} host
   * @param {{actions: [string,string][], intro: string, placeholder: string, getCode?: (key:string)=>string|null,
   *          onReply?: ()=>void}} opts
   */
  constructor(host, opts) {
    this.opts = opts;
    this.key = null;
    this.messages = [];
    this.streaming = false;
    this.reader = null;
    this.pollTimer = null;
    this.available = true;
    this.root = document.createElement("div");
    this.root.className = "chat";
    this.root.innerHTML = `
      <div class="chat-log" aria-live="polite"></div>
      <div class="chat-actions"></div>
      <form class="chat-form">
        <textarea rows="1" placeholder="${esc(opts.placeholder)}" spellcheck="true"></textarea>
        <button type="submit" class="btn btn-primary chat-send" title="Отправить (Enter)">${SEND_ICON}</button>
        <button type="button" class="btn chat-stop" hidden title="Остановить ответ">Стоп</button>
      </form>
      <div class="chat-foot"><span class="chat-model"></span><span class="chat-keys">Enter — отправить, Shift+Enter — перенос</span><span class="spacer"></span>
        <button type="button" class="link-btn chat-new">Новый диалог</button></div>`;
    host.appendChild(this.root);
    this.log = $(".chat-log", this.root);
    this.input = $("textarea", this.root);
    this.actionsEl = $(".chat-actions", this.root);
    this.actionsEl.innerHTML = opts.actions.map(([label], i) => `<button type="button" class="chip chat-act" data-i="${i}">${esc(label)}</button>`).join("");
    this.actionsEl.addEventListener("click", (e) => {
      const b = e.target.closest(".chat-act");
      if (b) this.send(opts.actions[+b.dataset.i][1]);
    });
    $(".chat-form", this.root).addEventListener("submit", (e) => { e.preventDefault(); this.send(this.input.value); });
    this.input.addEventListener("keydown", (e) => {
      if (e.key === "Enter" && !e.shiftKey && !e.isComposing) {
        e.preventDefault(); e.stopPropagation();
        this.send(this.input.value);
      }
    });
    this.input.addEventListener("input", () => this.autosize());
    $(".chat-stop", this.root).addEventListener("click", () => this.stop());
    $(".chat-new", this.root).addEventListener("click", () => this.reset());
  }

  autosize() {
    this.input.style.height = "auto";
    this.input.style.height = Math.min(this.input.scrollHeight + 2, 180) + "px";
    this.input.style.overflowY = this.input.scrollHeight > 178 ? "auto" : "hidden";
  }

  async setKey(key) {
    if (this.key === key) return;
    this.detach();
    this.key = key;
    this.messages = [];
    this.render();
    await this.refresh();
  }

  /** перестать показывать текущий поток (ответ на сервере допишется и сохранится) */
  detach() {
    if (this.reader) { try { this.reader.cancel(); } catch (e) { /* ignore */ } }
    this.reader = null;
    this.streaming = false;
    clearTimeout(this.pollTimer);
  }

  async refresh() {
    const key = this.key;
    let d;
    try {
      d = await api("GET", `/api/chat/${key}`);
    } catch (e) {
      if (key === this.key) this.renderError("Не удалось загрузить чат: " + e.message);
      return;
    }
    if (key !== this.key || this.streaming) return;
    this.available = d.available;
    this.messages = d.messages;
    $(".chat-model", this.root).textContent = d.available ? `Claude · ${d.model}` : "";
    this.render();
    clearTimeout(this.pollTimer);
    if (d.busy) {
      this.showPending();
      this.pollTimer = setTimeout(() => this.refresh(), 1500);
    }
    this.setBusy(d.busy);
  }

  setBusy(busy) {
    $(".chat-send", this.root).hidden = busy;
    $(".chat-stop", this.root).hidden = !busy;
    $$(".chat-act", this.root).forEach((b) => (b.disabled = busy || !this.available));
    $(".chat-new", this.root).disabled = busy;
  }

  render() {
    if (!this.available) {
      this.log.innerHTML = `<div class="chat-empty"><b>Claude Code не найден.</b><br>Установите Claude Code, войдите
        (команда <code>claude</code> в терминале WSL) и перезапустите тренажёр.</div>`;
      this.setBusy(false);
      $$(".chat-act", this.root).forEach((b) => (b.disabled = true));
      return;
    }
    if (!this.messages.length) {
      this.log.innerHTML = `<div class="chat-empty">${this.opts.intro}</div>`;
      return;
    }
    this.log.innerHTML = this.messages.map((m) => this.msgHtml(m)).join("");
    this.scrollDown(true);
  }

  msgHtml(m) {
    if (m.role === "user") return `<div class="msg msg-user">${esc(m.text)}</div>`;
    if (m.role === "error") return `<div class="msg msg-error">${esc(m.text)}</div>`;
    return `<div class="msg msg-claude">${md(m.text)}</div>`;
  }

  renderError(text) {
    this.log.insertAdjacentHTML("beforeend", `<div class="msg msg-error">${esc(text)}</div>`);
    this.scrollDown(true);
  }

  showPending() {
    if (!$(".msg-pending", this.log)) this.log.insertAdjacentHTML("beforeend", `<div class="msg msg-claude msg-pending"><span class="dots"><i></i><i></i><i></i></span></div>`);
    this.scrollDown(true);
  }

  scrollDown(force) {
    const nearBottom = this.log.scrollHeight - this.log.scrollTop - this.log.clientHeight < 80;
    if (force || nearBottom) this.log.scrollTop = this.log.scrollHeight;
  }

  async send(text) {
    text = (text || "").trim();
    if (!text || this.streaming || !this.key || !this.available) return;
    const key = this.key;
    const body = { message: text };
    const code = this.opts.getCode && this.opts.getCode(key);
    if (code != null) body.code = code;

    this.input.value = "";
    this.autosize();
    if (!this.messages.length) this.log.innerHTML = "";
    this.messages.push({ role: "user", text });
    this.log.insertAdjacentHTML("beforeend", this.msgHtml({ role: "user", text }));
    this.showPending();
    this.streaming = true;
    this.setBusy(true);

    let reply = "";
    let el = null;
    let raf = 0;
    const paint = () => {
      raf = 0;
      if (!el) { $(".msg-pending", this.log)?.remove(); this.log.insertAdjacentHTML("beforeend", `<div class="msg msg-claude streaming"></div>`); el = this.log.lastElementChild; }
      el.innerHTML = md(reply);
      this.scrollDown(false);
    };
    try {
      const r = await fetch(`/api/chat/${key}`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
      if (!r.ok) {
        let msg = `HTTP ${r.status}`;
        try { msg = (await r.json()).error || msg; } catch (e) { /* ignore */ }
        throw new Error(msg);
      }
      this.reader = r.body.getReader();
      const dec = new TextDecoder();
      let buf = "";
      for (;;) {
        const { value, done } = await this.reader.read();
        if (done) break;
        buf += dec.decode(value, { stream: true });
        let nl;
        while ((nl = buf.indexOf("\n")) >= 0) {
          const line = buf.slice(0, nl);
          buf = buf.slice(nl + 1);
          if (!line.trim()) continue;
          const ev = JSON.parse(line);
          if (ev.t === "delta") { reply += ev.text; if (!raf) raf = requestAnimationFrame(paint); }
          else if (ev.t === "error") throw new Error(ev.error);
        }
      }
    } catch (e) {
      if (key === this.key && this.streaming) {
        $(".msg-pending", this.log)?.remove();
        this.renderError(e.message === "Failed to fetch" ? "Сервер не отвечает — запущен ли python3 algo.py?" : e.message);
      }
    } finally {
      if (key === this.key && this.streaming) {
        this.streaming = false;
        this.reader = null;
        if (raf) { cancelAnimationFrame(raf); paint(); }
        el?.classList.remove("streaming");
        $(".msg-pending", this.log)?.remove();
        this.setBusy(false);
        await this.refresh();
        this.opts.onReply && this.opts.onReply();
      }
    }
  }

  async stop() {
    if (!this.key) return;
    try { await api("POST", `/api/chat/${this.key}/stop`, {}); } catch (e) { toast(e.message); }
  }

  async reset() {
    if (this.streaming || !this.key) return;
    if (this.messages.length && !confirm("Начать новый диалог? Текущая переписка удалится.")) return;
    try {
      await api("POST", `/api/chat/${this.key}/reset`, {});
    } catch (e) { toast(e.message); return; }
    this.messages = [];
    this.render();
    this.input.focus();
  }

  focus() { this.input.focus(); }
}
