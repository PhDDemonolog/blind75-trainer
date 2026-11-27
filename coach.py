"""Claude как интервьюер и наставник: чат через Claude Code CLI (`claude -p`).

Используется локальная установка Claude Code и её авторизация (подписка) — API-ключ не нужен.
Claude запускается без инструментов (`--tools ""`): он не читает и не меняет файлы, всё нужное
(условие, код, результаты тестов, прогресс) мы передаём в тексте сообщения.
Переписка и id сессии хранятся в .chat/<ключ>.json, продолжение диалога — через `--resume`.
"""
import hashlib
import json
import os
import shutil
import subprocess
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CHAT_DIR = ROOT / ".chat"
COACH_KEY = "coach"
REPLY_TIMEOUT = 300
MODEL = os.environ.get("ALGO_CLAUDE_MODEL", "sonnet")

_locks = {}
_locks_guard = threading.Lock()
_procs = {}  # key -> запущенный процесс claude (для «Стоп»)


def claude_bin():
    found = shutil.which("claude")
    if found:
        return found
    for p in (Path.home() / ".local/bin/claude", Path.home() / ".claude/local/claude"):
        if p.is_file() and os.access(p, os.X_OK):
            return str(p)
    return None


def lock_for(key):
    with _locks_guard:
        return _locks.setdefault(key, threading.Lock())


def stop(key):
    proc = _procs.get(key)
    if proc and proc.poll() is None:
        proc.kill()
        return True
    return False


# ---------------------------------------------------------------- хранилище

def _chat_file(key):
    return CHAT_DIR / f"{key}.json"


def load_chat(key):
    try:
        data = json.loads(_chat_file(key).read_text(encoding="utf-8"))
        if isinstance(data, dict) and isinstance(data.get("messages"), list):
            return data
    except (OSError, ValueError):
        pass
    return {"session_id": None, "messages": [], "ctx": {}}


def save_chat(key, data):
    CHAT_DIR.mkdir(exist_ok=True)
    f = _chat_file(key)
    tmp = f.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(tmp, f)


def reset_chat(key):
    try:
        _chat_file(key).unlink()
    except OSError:
        pass


# ---------------------------------------------------------------- промпты

COMMON = """Пользователь готовится к алгоритмической секции собеседования и решает задачи Blind 75 на Python
в локальном веб-тренажёре (редактор, тесты, две встроенные подсказки, эталонное решение).
Отвечай по-русски, коротко и по делу, как живой собеседник: обычно 2–8 предложений, без воды и лести.
Названия задач, идентификаторы и код — как есть. Форматирование — Markdown: короткие абзацы, списки,
`инлайн-код`, блоки ```python. Не используй таблицы и заголовки крупнее ###.
Блоки «[Контекст тренажёра] … [/Контекст]» в сообщениях пользователя добавляются автоматически
(условие, текущий код, результаты тестов, прогресс) — это не реплики пользователя, не пересказывай их.
У тебя нет инструментов: не обещай что-то открыть, запустить или изменить в файлах."""

PROBLEM_PROMPT = COMMON + """

Ты — опытный интервьюер на алгоритмической секции и наставник по конкретной задаче.
Правила:
- Не давай готовое решение и полный код, пока пользователь явно не попросит («покажи решение», «напиши код»).
  Исправленный код тоже не пиши — показывай место и причину, исправит пользователь сам.
- Подсказки — по возрастанию, одна ступень за раз: наводящий вопрос → наблюдение/структура данных →
  идея алгоритма → набросок/псевдокод. Учитывай, какие подсказки уже были в диалоге.
- Ревью кода: корректность (назови конкретный вход, на котором ломается), сложность по времени и памяти,
  граничные случаи (пусто, один элемент, дубликаты, отрицательные, переполнение, глубина рекурсии),
  читаемость, и что спросил бы интервьюер дальше (follow-up, оптимизация). Если всё хорошо — так и скажи.
- Падающие тесты: помоги найти причину (какой кейс, какая ветка, что проверить), но не переписывай код.
- Мок-интервью: веди себя как настоящий интервьюер. Коротко сформулируй задачу, жди уточняющих вопросов,
  попроси проговорить подход и сложность до кода, задавай по одному вопросу за раз, потом попроси написать
  код в редакторе и прогнать тесты. По запросу «оцени» или в конце — оценка по критериям
  (понимание задачи, подход, сложность, код, коммуникация) и итог: Strong Hire / Hire / Lean No / No Hire.
- Если пользователь спрашивает теорию (структура данных, приём, сложность) — объясни понятно, с маленьким
  примером, не решая при этом саму задачу."""

COACH_PROMPT = COMMON + """

Ты — наставник, который ведёт подготовку целиком: планирует занятия, следит за прогрессом,
помогает с интервальным повторением и подбирает следующие задачи.
- Опирайся на прогресс из контекста: что решено, что начато и брошено, где брались подсказки или
  подсматривалось решение, давно ли решалось, время решения.
- План на сессию: 2–5 конкретных задач (номер и название) с коротким «зачем», в разумном порядке
  (разогрев → основное → повтор). Учитывай время, если пользователь его назвал.
- Повторение: решённые давно, решённые с подсказками/подсмотренным эталоном или медленно — кандидаты.
- Слабые темы — по доле нерешённых и по «подсмотренным» задачам; предлагай, с чего начать тему.
- Можешь провести мок-интервью: выбери подходящую нерешённую задачу, формулируй условие сам, веди как
  интервьюер (по одному вопросу за раз). Скажи номер задачи, чтобы пользователь открыл её в тренажёре.
- Задачи за пользователя не решай и полного кода не пиши, если об этом прямо не просят."""


def _fmt_ts(ts):
    if not ts:
        return "—"
    days = int((time.time() - ts) // 86400)
    return "сегодня" if days == 0 else f"{days} дн. назад"


def _fmt_dur(sec):
    if sec is None:
        return "—"
    return f"{sec // 60}:{sec % 60:02d}"


def problem_context(p, template):
    return (f"Задача #{p['id']} {p['title']} ({p['difficulty']}, тема: {p['topic_title']}).\n"
            f"Условие:\n{p['statement']}\n\nЗаготовка (сигнатура):\n```python\n{template.strip()}\n```")


def run_context(res):
    if not res:
        return "Тесты в этой сессии ещё не запускались."
    names = {"ok": "все тесты пройдены", "fail": "неверный ответ", "tle": "превышено время",
             "crash": "ошибка выполнения"}
    out = [f"Последний запуск тестов: {names.get(res['status'], res['status'])}, "
           f"пройдено {res.get('passed', 0)}/{res.get('total', 0)}."]
    for f in (res.get("fails") or [])[:3]:
        line = f"- тест {f.get('n')}: {f.get('desc', '')}"
        if f.get("error"):
            line += f"\n  ошибка: {f['error'].strip()[-600:]}"
        else:
            line += f"\n  ожидалось: {f.get('expected')}\n  получено: {f.get('got')}"
        out.append(line)
    if res.get("error"):
        out.append("Traceback:\n" + res["error"].strip()[-1500:])
    if res.get("stdout"):
        out.append("Вывод print (обрезано):\n" + res["stdout"].strip()[-800:])
    return "\n".join(out)


def progress_line(e):
    st = {"solved": "решена", "attempted": "начата, не решена", "todo": "не начата"}[e["status"]]
    bits = [st]
    if e["attempts"]:
        bits.append(f"запусков тестов: {e['attempts']}")
    if e["hints"]:
        bits.append(f"открыто встроенных подсказок: {e['hints']}")
    if e["peeked"]:
        bits.append("подсматривал эталон")
    if e["solved_at"]:
        bits.append(f"решена {_fmt_ts(e['solved_at'])}")
    if e["best_time"] is not None:
        bits.append(f"лучшее время {_fmt_dur(e['best_time'])}")
    if e["started_at"]:
        bits.append(f"таймер идёт {_fmt_dur(int(time.time() - e['started_at']))}")
    return ", ".join(bits)


def coach_context(meta, entry_of):
    lines = [f"Сегодня {time.strftime('%Y-%m-%d')}. Прогресс по всем задачам (номер, название, сложность — статус):"]
    topic = None
    solved = 0
    for p in meta:
        if p["topic"] != topic:
            topic = p["topic"]
            lines.append(f"\n{p['topic_title']}:")
        e = entry_of(p["slug"])
        solved += e["status"] == "solved"
        lines.append(f"  #{p['id']} {p['title']} ({p['difficulty'][0]}) — {progress_line(e)}")
    lines.insert(1, f"Решено {solved}/{len(meta)}.")
    return "\n".join(lines)


def _digest(s):
    return hashlib.sha1(s.encode("utf-8")).hexdigest()[:16]


def build_message(chat, user_text, parts):
    """parts: [(имя, текст)] — блоки контекста. В сообщение попадают только изменившиеся с прошлого раза
    (Claude помнит предыдущие в рамках сессии). Для новой сессии — все."""
    fresh = not chat.get("session_id")
    ctx = {} if fresh else dict(chat.get("ctx") or {})
    changed = []
    for name, text in parts:
        d = _digest(text)
        if ctx.get(name) != d:
            changed.append(text)
            ctx[name] = d
    msg = user_text
    if changed:
        msg = "[Контекст тренажёра]\n" + "\n\n".join(changed) + "\n[/Контекст]\n\n" + user_text
    return msg, ctx


# ---------------------------------------------------------------- запуск claude

def stream_reply(key, system_prompt, user_text, parts, emit):
    """Запускает claude, стримит ответ через emit(dict) и сохраняет переписку.
    Если клиент ушёл (emit бросил OSError), ответ дочитывается и сохраняется — прервать можно только stop()."""
    client = {"gone": False}

    def send(obj):
        if client["gone"]:
            return
        try:
            emit(obj)
        except OSError:
            client["gone"] = True

    exe = claude_bin()
    if not exe:
        send({"t": "error", "error": "Claude Code не найден. Установите его и войдите (`claude` в терминале), "
                                     "затем перезапустите тренажёр."})
        return None
    chat = load_chat(key)
    message, ctx = build_message(chat, user_text, parts)
    chat["messages"].append({"role": "user", "text": user_text, "ts": time.time()})
    save_chat(key, chat)

    CHAT_DIR.mkdir(exist_ok=True)
    cmd = [exe, "-p", "--output-format", "stream-json", "--verbose", "--include-partial-messages",
           "--tools", "", "--strict-mcp-config", "--disable-slash-commands", "--setting-sources", "",
           "--model", MODEL, "--system-prompt", system_prompt]
    if chat.get("session_id"):
        cmd += ["--resume", chat["session_id"]]

    text, error, session_id = "", None, chat.get("session_id")
    proc = subprocess.Popen(cmd, cwd=str(CHAT_DIR), stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace", bufsize=1)
    _procs[key] = proc
    timed_out = threading.Event()

    def on_timeout():
        timed_out.set()
        proc.kill()

    killer = threading.Timer(REPLY_TIMEOUT, on_timeout)
    killer.start()
    err_chunks = []
    err_reader = threading.Thread(target=lambda: err_chunks.append(proc.stderr.read()), daemon=True)
    err_reader.start()
    try:
        proc.stdin.write(message)
        proc.stdin.close()
        for line in proc.stdout:
            try:
                d = json.loads(line)
            except ValueError:
                continue
            t = d.get("type")
            if t == "system" and d.get("subtype") == "init":
                session_id = d.get("session_id") or session_id
            elif t == "stream_event":
                ev = d.get("event") or {}
                delta = ev.get("delta") or {}
                if ev.get("type") == "content_block_delta" and delta.get("type") == "text_delta":
                    text += delta.get("text", "")
                    send({"t": "delta", "text": delta.get("text", "")})
            elif t == "assistant" and not text:
                # на случай, если частичные сообщения не пришли
                for block in (d.get("message") or {}).get("content") or []:
                    if block.get("type") == "text":
                        text += block.get("text", "")
                send({"t": "delta", "text": text})
            elif t == "result":
                session_id = d.get("session_id") or session_id
                if d.get("is_error") or d.get("subtype") != "success":
                    error = d.get("result") or "; ".join(map(str, d.get("errors") or [])) or "ошибка Claude"
                elif not text and d.get("result"):
                    text = d["result"]
                    send({"t": "delta", "text": text})
    except OSError:  # claude упал до чтения stdin
        pass
    finally:
        _procs.pop(key, None)
        killer.cancel()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()
        err_reader.join(timeout=2)

    killed = proc.returncode == -9
    cut = killed and bool(text)  # остановлено «Стоп»/таймаутом посреди ответа — сохраняем то, что успело прийти
    if killed and not text:
        error = f"Нет ответа за {REPLY_TIMEOUT} с — попробуйте ещё раз." if timed_out.is_set() else "Остановлено."
    elif not text and not error:
        tail = "".join(err_chunks).strip()[-600:]
        error = f"Claude завершился без ответа (код {proc.returncode})" + (f": {tail}" if tail else "")

    chat = load_chat(key)  # диалог могли сбросить, пока шёл ответ
    if chat["messages"] and chat["messages"][-1].get("role") == "user":
        if text:
            chat["messages"].append({"role": "assistant", "text": text + (" …" if cut else ""), "ts": time.time()})
            chat["session_id"] = session_id
            chat["ctx"] = ctx
        elif chat.get("session_id") and "session" in (error or "").lower():
            chat["session_id"] = None  # сессия потерялась — следующий запрос начнёт новую с полным контекстом
            chat["ctx"] = {}
        if error and not text:
            chat["messages"].append({"role": "error", "text": error, "ts": time.time()})
        save_chat(key, chat)
    if text and error:
        error = None  # ответ есть — показываем его, служебную ошибку в конце не дублируем
    send({"t": "error", "error": error} if error else {"t": "done", "cut": cut})
    return text
