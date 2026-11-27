#!/usr/bin/env python3
"""Blind 75 — локальный тренажёр.

    python3 algo.py                    запустить веб-интерфейс (http://127.0.0.1:8075)
    python3 algo.py --port 9000 --no-browser
    python3 algo.py test two_sum       прогнать тесты задачи в терминале (номер, slug или часть slug)
    python3 algo.py test 3 --ref       прогнать эталонное решение
    python3 algo.py selftest           проверить все эталоны (--stubs: все заглушки должны падать)
"""
import argparse
import copy
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import traceback
from concurrent.futures import ThreadPoolExecutor
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import coach

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "_data"
STATIC = ROOT / "static"
PROGRESS = ROOT / ".progress.json"
ATTEMPTS = ROOT / ".attempts"
ALGO = Path(__file__).resolve()
TIMEOUT = 10
STDOUT_LIMIT = 20_000
REPR_LIMIT = 120
VALUE_LIMIT = 400


def load_meta():
    return json.loads((DATA / "meta.json").read_text(encoding="utf-8"))


META = load_meta()
BY_SLUG = {p["slug"]: p for p in META}


def short(x, limit=REPR_LIMIT):
    try:
        r = repr(x)
    except Exception as e:  # noqa: BLE001
        r = f"<repr упал: {type(e).__name__}>"
    return r if len(r) <= limit else r[: limit - 3] + "..."


# ======================================================================
# Исполнение тестов (дочерний процесс)
# ======================================================================

def fmt_exc(e):
    """Traceback без фреймов харнесса и тестов."""
    tbe = traceback.TracebackException.from_exception(e)
    frames = [f for f in tbe.stack
              if f.filename != str(ALGO) and not f.filename.startswith(str(DATA / "tests"))
              and not f.filename.startswith("<frozen")]
    tbe.stack = traceback.StackSummary.from_list(frames)
    text = "".join(tbe.format())
    if len(text) > 4000:
        text = text[:1500] + "\n...\n" + text[-2400:]
    return text


class CappedWriter:
    def __init__(self, limit=STDOUT_LIMIT):
        self.parts, self.size, self.limit, self.truncated = [], 0, limit, False

    def write(self, s):
        s = str(s)
        if self.size < self.limit:
            take = s[: self.limit - self.size]
            self.parts.append(take)
            self.size += len(take)
            if len(take) < len(s):
                self.truncated = True
        elif s:
            self.truncated = True
        return len(s)

    def flush(self):
        pass

    def isatty(self):
        return False

    def text(self):
        t = "".join(self.parts)
        return t + ("\n… вывод обрезан (лимит 20 КБ)" if self.truncated else "")


class Tester:
    """Объект t в файлах тестов."""

    def __init__(self, checkpoint):
        self.total = 0
        self.passed = 0
        self.fails = []
        self.current = None
        self.checkpoint = checkpoint

    def _start(self, desc):
        self.total += 1
        self.current = {"n": self.total, "desc": desc}
        self.checkpoint()

    def _fail(self, desc, expected, got=None, error=None, has_got=True):
        self.fails.append({
            "n": self.total, "desc": desc, "expected": short(expected, VALUE_LIMIT),
            "got": short(got, VALUE_LIMIT) if has_got else None, "error": error,
        })

    def _compare(self, desc, got, expected, norm):
        try:
            ok = bool(norm(got) == norm(expected)) if norm else bool(got == expected)
            note = None
        except Exception as e:  # noqa: BLE001
            ok, note = False, f"ответ в неожиданном формате ({type(e).__name__}: {e})"
        if ok:
            self.passed += 1
        else:
            self._fail(desc, expected, got, note)

    def __call__(self, func, args, expected, norm=None):
        name = getattr(func, "__name__", "f")
        desc = f"{name}({', '.join(short(a) for a in args)})"
        self._start(desc)
        try:
            got = func(*copy.deepcopy(args))
        except (Exception, SystemExit) as e:
            self._fail(desc, expected, error=fmt_exc(e), has_got=False)
            return
        self._compare(desc, got, expected, norm)

    def eq(self, got, expected, desc):
        self._start(desc)
        if callable(got):
            try:
                got = got()
            except (Exception, SystemExit) as e:
                self._fail(desc, expected, error=fmt_exc(e), has_got=False)
                return
        self._compare(desc, got, expected, None)


def load_module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def child_run(slug, target, out_path):
    sys.path.insert(0, str(ROOT))
    sys.setrecursionlimit(5000)
    cap = CappedWriter()
    sys.stdout = sys.stderr = cap
    state = {"status": "running", "total": 0, "passed": 0, "fails": [], "current": None,
             "stdout": "", "error": None, "elapsed": 0.0}
    t0 = time.perf_counter()

    def dump():
        state["stdout"] = cap.text()
        state["elapsed"] = round(time.perf_counter() - t0, 4)
        tmp = out_path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(state, f, ensure_ascii=False)
        os.replace(tmp, out_path)

    try:
        mod = load_module(target, "solution")
    except BaseException as e:  # noqa: BLE001  (SyntaxError, SystemExit, ...)
        state["status"] = "crash"
        state["error"] = "Ошибка при загрузке файла решения:\n" + fmt_exc(e)
        dump()
        return

    tests = load_module(DATA / "tests" / f"{slug}.py", f"tests_{slug}")
    tester = Tester(lambda: (state.update(total=tester.total, passed=tester.passed,
                                          fails=tester.fails[:20], current=tester.current), dump()))
    t0 = time.perf_counter()
    try:
        tests.run(tester, mod)
    except (Exception, SystemExit) as e:
        state["status"] = "crash"
        msg = fmt_exc(e)
        if isinstance(e, AttributeError) and "solution" in str(e):
            msg += "\nПроверьте, что имя функции/класса совпадает с заглушкой."
        state["error"] = msg
    else:
        state["status"] = "ok" if tester.total and tester.passed == tester.total else "fail"
    state.update(total=tester.total, passed=tester.passed, fails=tester.fails[:20], current=None)
    dump()


def run_tests(slug, target, timeout=TIMEOUT):
    """Прогоняет тесты в отдельном процессе. Возвращает dict результата."""
    fd, out_path = tempfile.mkstemp(prefix=f"algo_{slug}_", suffix=".json")
    os.close(fd)
    os.unlink(out_path)
    cmd = [sys.executable, str(ALGO), "_run", slug, str(target), out_path]
    wall = time.perf_counter()
    proc = subprocess.Popen(cmd, cwd=str(ROOT), stdin=subprocess.DEVNULL,
                            stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    tle = False
    try:
        _, err = proc.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        proc.kill()
        _, err = proc.communicate()
        tle = True
    wall = time.perf_counter() - wall
    res = None
    try:
        with open(out_path, encoding="utf-8") as f:
            res = json.load(f)
    except (OSError, ValueError):
        pass
    finally:
        for p in (out_path, out_path + ".tmp"):
            try:
                os.unlink(p)
            except OSError:
                pass
    if res is None:
        res = {"status": "crash", "total": 0, "passed": 0, "fails": [], "stdout": "", "current": None,
               "elapsed": round(wall, 4),
               "error": None if tle else ("Процесс с тестами аварийно завершился "
                                          f"(код {proc.returncode}).\n" + err.decode(errors="replace")[-3000:])}
    if tle:
        res["status"] = "tle"
        res["elapsed"] = round(wall, 2)
        cur = res.get("current")
        res["error"] = (f"Превышено время: {timeout} c. "
                        + (f"Завис на тесте #{cur['n']}: {cur['desc']}" if cur else "Завис до запуска тестов.")
                        + "\nВозможно, бесконечный цикл или слишком медленный алгоритм.")
    res.pop("current", None)
    return res


# ======================================================================
# Прогресс
# ======================================================================

_progress_lock = threading.Lock()


def _empty_entry():
    return {"status": "todo", "attempts": 0, "solves": 0, "solved_at": None, "last_run": None,
            "started_at": None, "best_time": None, "hints": 0, "peeked": False}


def load_progress():
    if not PROGRESS.exists():
        return {}
    try:
        data = json.loads(PROGRESS.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except ValueError:
        shutil.copy(PROGRESS, PROGRESS.with_suffix(f".broken-{int(time.time())}.json"))
        return {}


def save_progress(data):
    tmp = PROGRESS.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(tmp, PROGRESS)


def entry(prog, slug):
    e = _empty_entry()
    e.update(prog.get(slug) or {})
    return e


def update_progress(slug, fn):
    with _progress_lock:
        prog = load_progress()
        e = entry(prog, slug)
        out = fn(e)
        prog[slug] = e
        save_progress(prog)
        return e, out


def record_run(slug, res):
    def fn(e):
        now = time.time()
        e["attempts"] += 1
        e["last_run"] = now
        solve_time = None
        if res["status"] == "ok":
            e["status"] = "solved"
            e["solves"] += 1
            e["solved_at"] = now
            if e["started_at"]:
                solve_time = round(now - e["started_at"])
                e["best_time"] = solve_time if e["best_time"] is None else min(e["best_time"], solve_time)
                e["started_at"] = None
        elif e["status"] != "solved":
            e["status"] = "attempted"
        return solve_time

    return update_progress(slug, fn)


# ======================================================================
# Задачи: файлы
# ======================================================================

def problem_path(slug):
    return ROOT / BY_SLUG[slug]["path"]


def read_code(slug):
    p = problem_path(slug)
    if not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(DATA / "templates" / f"{slug}.py", p)
    return p.read_text(encoding="utf-8")


def write_code(slug, code):
    p = problem_path(slug)
    p.parent.mkdir(parents=True, exist_ok=True)
    if not p.exists() or p.read_text(encoding="utf-8") != code:
        p.write_text(code, encoding="utf-8")


def reset_code(slug):
    p = problem_path(slug)
    template = (DATA / "templates" / f"{slug}.py").read_text(encoding="utf-8")
    backup = None
    if p.exists() and p.read_text(encoding="utf-8") != template:
        ATTEMPTS.mkdir(exist_ok=True)
        backup = ATTEMPTS / f"{slug}_{time.strftime('%Y%m%d-%H%M%S')}.py"
        shutil.copy(p, backup)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(template, encoding="utf-8")
    return template, (str(backup.relative_to(ROOT)) if backup else None)


def solution_code(slug):
    return (DATA / "solutions" / f"{slug}.py").read_text(encoding="utf-8")


def resolve(x):
    """Номер, slug, уникальная подстрока slug или путь к файлу."""
    x = x.strip()
    if x.isdigit() and 1 <= int(x) <= len(META):
        return META[int(x) - 1]["slug"]
    stem = Path(x).stem
    if stem in BY_SLUG:
        return stem
    cands = [p["slug"] for p in META if stem.lower() in p["slug"]]
    if len(cands) == 1:
        return cands[0]
    if not cands:
        sys.exit(f"Задача «{x}» не найдена.")
    sys.exit(f"«{x}» неоднозначно: {', '.join(cands)}")


# ======================================================================
# HTTP-сервер
# ======================================================================

_run_locks = {p["slug"]: threading.Lock() for p in META}
_last_results = {}  # slug -> результат последнего прогона в веб-интерфейсе (для контекста Claude)
MIME = {".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8",
        ".css": "text/css; charset=utf-8", ".svg": "image/svg+xml", ".png": "image/png",
        ".ico": "image/x-icon", ".json": "application/json"}
ROUTE = re.compile(r"^/api/problems/([a-z0-9_]+)(?:/(code|run|reset|solution|timer|hints)(?:/(\d+))?)?$")
CHAT_ROUTE = re.compile(r"^/api/chat/([a-z0-9_]+)(?:/(reset|stop))?$")
DOCSTRING = re.compile(r'^\s*(?:"""|\'\'\')(?:.|\n)*?(?:"""|\'\'\')[ \t]*\n?')


def strip_docstring(code):
    """Убирает docstring с условием (Claude получает условие отдельно). Возвращает (код, номер первой строки)."""
    m = DOCSTRING.match(code)
    if not m:
        return code, 1
    rest = code[m.end():]
    skipped = code[: m.end()].count("\n")
    stripped = rest.lstrip("\n")
    return stripped, 1 + skipped + (len(rest) - len(stripped))


def chat_parts(slug, code):
    p = BY_SLUG[slug]
    template, _ = strip_docstring((DATA / "templates" / f"{slug}.py").read_text(encoding="utf-8"))
    body, first = strip_docstring(code)
    return [
        ("problem", coach.problem_context(p, template)),
        ("status", "Статус задачи в тренажёре: " + coach.progress_line(entry(load_progress(), slug)) + "."),
        ("code", f"Текущий код пользователя (файл {p['path']}, docstring с условием опущен, "
                 f"код начинается со строки {first}):\n```python\n{body.rstrip()}\n```"),
        ("run", coach.run_context(_last_results.get(slug))),
    ]


def public_meta(p, prog):
    d = {k: v for k, v in p.items() if k not in ("hints", "statement")}
    d["progress"] = entry(prog, p["slug"])
    return d


class Handler(BaseHTTPRequestHandler):
    server_version = "blind75"
    allowed_hosts = set()

    def log_message(self, fmt, *args):
        if os.environ.get("ALGO_DEBUG"):
            super().log_message(fmt, *args)

    # --- helpers ---
    def send_json(self, obj, status=200):
        body = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def error(self, status, msg):
        self.send_json({"error": msg}, status)

    def read_json(self):
        n = int(self.headers.get("Content-Length") or 0)
        if n > 2_000_000:
            raise ValueError("слишком большой запрос")
        raw = self.rfile.read(n) if n else b"{}"
        data = json.loads(raw or b"{}")
        if not isinstance(data, dict):
            raise ValueError("ожидался JSON-объект")
        return data

    def guard(self, write=False):
        """Защита от запросов с чужих сайтов: проверяем Host и (для записи) Content-Type."""
        host = (self.headers.get("Host") or "").lower()
        if host not in self.allowed_hosts:
            self.error(HTTPStatus.FORBIDDEN, "недопустимый Host")
            return False
        if write and not (self.headers.get("Content-Type") or "").startswith("application/json"):
            self.error(HTTPStatus.UNSUPPORTED_MEDIA_TYPE, "нужен Content-Type: application/json")
            return False
        return True

    # --- static ---
    def serve_static(self, rel):
        target = (STATIC / rel).resolve()
        if not str(target).startswith(str(STATIC.resolve()) + os.sep) or not target.is_file():
            self.error(HTTPStatus.NOT_FOUND, "не найдено")
            return
        body = target.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", MIME.get(target.suffix, "application/octet-stream"))
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        self.wfile.write(body)

    # --- routing ---
    def do_GET(self):
        if not self.guard():
            return
        path = self.path.split("?", 1)[0]
        if path in ("/", "/index.html"):
            return self.serve_static("index.html")
        if path.startswith("/static/"):
            return self.serve_static(path[len("/static/"):])
        if path == "/favicon.ico":
            return self.serve_static("favicon.svg")
        if path == "/api/problems":
            prog = load_progress()
            return self.send_json({"problems": [public_meta(p, prog) for p in META], "now": time.time()})
        cm = CHAT_ROUTE.match(path)
        if cm and not cm.group(2) and chat_key_ok(cm.group(1)):
            key = cm.group(1)
            busy = coach.lock_for(key).locked()
            return self.send_json({"available": bool(coach.claude_bin()), "model": coach.MODEL, "busy": busy,
                                   "messages": coach.load_chat(key)["messages"]})
        m = ROUTE.match(path)
        if not m or m.group(1) not in BY_SLUG:
            return self.error(HTTPStatus.NOT_FOUND, "неизвестная задача или путь")
        slug, action, num = m.groups()
        p = BY_SLUG[slug]
        if action is None:
            e = entry(load_progress(), slug)
            d = public_meta(p, {slug: e})
            d.update(statement=p["statement"], code=read_code(slug), hints_total=len(p["hints"]),
                     hints_opened=p["hints"][: e["hints"]], now=time.time())
            return self.send_json(d)
        if action == "hints" and num:
            n = int(num)
            if not 1 <= n <= len(p["hints"]):
                return self.error(HTTPStatus.NOT_FOUND, "нет такой подсказки")
            e, _ = update_progress(slug, lambda e: e.__setitem__("hints", max(e["hints"], n)))
            return self.send_json({"n": n, "hint": p["hints"][n - 1], "progress": e})
        if action == "solution":
            e, _ = update_progress(slug, lambda e: e.__setitem__("peeked", True))
            return self.send_json({"code": solution_code(slug), "progress": e})
        return self.error(HTTPStatus.METHOD_NOT_ALLOWED, "метод не поддерживается")

    def do_PUT(self):
        if not self.guard(write=True):
            return
        m = ROUTE.match(self.path)
        if not m or m.group(1) not in BY_SLUG or m.group(2) != "code":
            return self.error(HTTPStatus.NOT_FOUND, "неизвестная задача или путь")
        try:
            code = self.read_json().get("code")
        except ValueError as e:
            return self.error(HTTPStatus.BAD_REQUEST, f"некорректный JSON: {e}")
        if not isinstance(code, str):
            return self.error(HTTPStatus.BAD_REQUEST, "поле code должно быть строкой")
        write_code(m.group(1), code)
        return self.send_json({"saved": True})

    def do_POST(self):
        if not self.guard(write=True):
            return
        cm = CHAT_ROUTE.match(self.path)
        if cm and chat_key_ok(cm.group(1)):
            return self.handle_chat(cm.group(1), cm.group(2))
        m = ROUTE.match(self.path)
        if not m or m.group(1) not in BY_SLUG:
            return self.error(HTTPStatus.NOT_FOUND, "неизвестная задача или путь")
        slug, action, _ = m.groups()
        try:
            body = self.read_json()
        except ValueError as e:
            return self.error(HTTPStatus.BAD_REQUEST, f"некорректный JSON: {e}")

        if action == "run":
            code = body.get("code")
            if code is not None and not isinstance(code, str):
                return self.error(HTTPStatus.BAD_REQUEST, "поле code должно быть строкой")
            lock = _run_locks[slug]
            if not lock.acquire(blocking=False):
                return self.error(HTTPStatus.CONFLICT, "тесты этой задачи уже выполняются")
            try:
                if code is not None:
                    write_code(slug, code)
                else:
                    read_code(slug)
                res = run_tests(slug, problem_path(slug))
            finally:
                lock.release()
            _last_results[slug] = res
            e, solve_time = record_run(slug, res)
            res.update(solve_time=solve_time, progress=e)
            return self.send_json(res)

        if action == "reset":
            code, backup = reset_code(slug)
            return self.send_json({"code": code, "backup": backup})

        if action == "timer":
            act = body.get("action")
            if act not in ("start", "stop"):
                return self.error(HTTPStatus.BAD_REQUEST, "action должен быть start или stop")
            e, _ = update_progress(slug, lambda e: e.__setitem__(
                "started_at", time.time() if act == "start" else None))
            return self.send_json({"progress": e, "now": time.time()})

        return self.error(HTTPStatus.METHOD_NOT_ALLOWED, "метод не поддерживается")


    # --- Claude ---
    def handle_chat(self, key, action):
        try:
            body = self.read_json()
        except ValueError as e:
            return self.error(HTTPStatus.BAD_REQUEST, f"некорректный JSON: {e}")
        lock = coach.lock_for(key)
        if action == "stop":
            return self.send_json({"stopped": coach.stop(key)})
        if action == "reset":
            if lock.locked():
                return self.error(HTTPStatus.CONFLICT, "дождитесь окончания ответа")
            coach.reset_chat(key)
            return self.send_json({"messages": []})
        text = body.get("message")
        if not isinstance(text, str) or not text.strip():
            return self.error(HTTPStatus.BAD_REQUEST, "пустое сообщение")
        code = body.get("code")
        if code is not None and not isinstance(code, str):
            return self.error(HTTPStatus.BAD_REQUEST, "поле code должно быть строкой")
        if not lock.acquire(blocking=False):
            return self.error(HTTPStatus.CONFLICT, "Claude ещё отвечает на предыдущее сообщение")
        try:
            if key == coach.COACH_KEY:
                prog = load_progress()
                prompt = coach.COACH_PROMPT
                parts = [("progress", coach.coach_context(META, lambda s: entry(prog, s)))]
            else:
                if code is not None:
                    write_code(key, code)
                prompt = coach.PROBLEM_PROMPT
                parts = chat_parts(key, read_code(key))
            self.send_response(200)
            self.send_header("Content-Type", "application/x-ndjson; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.close_connection = True

            def emit(obj):
                self.wfile.write((json.dumps(obj, ensure_ascii=False) + "\n").encode("utf-8"))
                self.wfile.flush()

            emit({"t": "start"})
            coach.stream_reply(key, prompt, text.strip(), parts, emit)
        except OSError:
            pass  # клиент ушёл до начала ответа
        finally:
            lock.release()


def chat_key_ok(key):
    return key == coach.COACH_KEY or key in BY_SLUG


def serve(port, open_browser):
    Handler.allowed_hosts = {f"127.0.0.1:{port}", f"localhost:{port}"}
    try:
        httpd = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    except OSError as e:
        sys.exit(f"Не удалось занять порт {port}: {e}. Попробуйте --port 9000.")
    httpd.daemon_threads = True
    url = f"http://127.0.0.1:{port}/"
    solved = sum(1 for p in META if entry(load_progress(), p["slug"])["status"] == "solved")
    print(f"Blind 75 · решено {solved}/{len(META)}\nОткройте {url}  (Ctrl+C — остановить)")
    if open_browser:
        threading.Timer(0.4, lambda: _open(url)).start()
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nПока!")


def _in_wsl():
    return bool(os.environ.get("WSL_DISTRO_NAME")) or "microsoft" in os.uname().release.lower() \
        if hasattr(os, "uname") else False


def _open(url):
    # в WSL открываем браузер Windows: сервер на 127.0.0.1 доступен оттуда через localhost-проброс WSL2
    if _in_wsl():
        for cmd in (["cmd.exe", "/c", "start", "", url], ["explorer.exe", url]):
            try:
                subprocess.Popen(cmd, cwd="/mnt/c" if os.path.isdir("/mnt/c") else None,
                                 stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                return
            except OSError:
                continue
    import webbrowser
    try:
        webbrowser.open(url)
    except Exception:  # noqa: BLE001
        pass


# ======================================================================
# CLI
# ======================================================================

USE_COLOR = sys.stdout.isatty() and not os.environ.get("NO_COLOR")


def c(text, code):
    return f"\033[{code}m{text}\033[0m" if USE_COLOR else text


def print_result(p, res):
    status = res["status"]
    head = f"#{p['id']} {p['title']}"
    if status == "ok":
        print(c(f"✓ {head}: {res['passed']}/{res['total']} тестов пройдено ({res['elapsed']:.2f} c)", "32"))
    elif status == "fail":
        print(c(f"✗ {head}: {res['passed']}/{res['total']} тестов пройдено ({res['elapsed']:.2f} c)", "31"))
    elif status == "tle":
        print(c(f"⏱ {head}: Time Limit Exceeded", "33"))
    else:
        print(c(f"✗ {head}: ошибка выполнения", "31"))
    for f in res["fails"][:3]:
        print(c(f"\n  тест #{f['n']}: {f['desc']}", "1"))
        if f["error"] and f["got"] is None:
            print("    " + f["error"].rstrip().replace("\n", "\n    "))
        else:
            print(f"    ожидалось: {f['expected']}\n    получено:  {f['got']}")
            if f["error"]:
                print(f"    {f['error']}")
    if len(res["fails"]) > 3:
        print(f"\n  … и ещё {len(res['fails']) - 3} проваленных")
    if res.get("error"):
        print("\n" + res["error"].rstrip())
    if res.get("stdout"):
        print(c("\n--- вывод ---", "2"))
        print(res["stdout"].rstrip())


def cmd_test(args):
    slug = resolve(args.problem)
    p = BY_SLUG[slug]
    if args.ref:
        res = run_tests(slug, DATA / "solutions" / f"{slug}.py", args.timeout)
    else:
        read_code(slug)
        res = run_tests(slug, problem_path(slug), args.timeout)
        e, solve_time = record_run(slug, res)
        if solve_time:
            print(f"Время решения: {solve_time // 60}:{solve_time % 60:02d}")
    print_result(p, res)
    sys.exit(0 if res["status"] == "ok" else 1)


def cmd_selftest(args):
    stubs = args.stubs
    src = (DATA / "templates") if stubs else (DATA / "solutions")

    def one(p):
        return p, run_tests(p["slug"], src / f"{p['slug']}.py", args.timeout)

    bad = []
    with ThreadPoolExecutor(max_workers=os.cpu_count() or 4) as ex:
        for p, res in ex.map(one, META):
            ok = (res["status"] != "ok") if stubs else (res["status"] == "ok" and res["elapsed"] < 1.0)
            mark = c("✓", "32") if ok else c("✗", "31")
            print(f"{mark} #{p['id']:<2} {p['slug']:<42} {res['status']:<5} "
                  f"{res['passed']}/{res['total']}  {res['elapsed']:.3f} c")
            if not ok:
                bad.append((p, res))
    what = "заглушек" if stubs else "эталонов"
    if bad:
        print(c(f"\nПроблемы у {len(bad)} {what}:", "31"))
        for p, res in bad:
            print_result(p, res)
        sys.exit(1)
    print(c(f"\nВсе {len(META)} {what} в порядке.", "32"))


def main():
    if len(sys.argv) >= 2 and sys.argv[1] == "_run":
        child_run(*sys.argv[2:5])
        return
    ap = argparse.ArgumentParser(description="Blind 75 — локальный тренажёр")
    ap.add_argument("--port", type=int, default=8075)
    ap.add_argument("--no-browser", action="store_true")
    ap.add_argument("--claude-model", default=None,
                    help="модель для чата с Claude: sonnet (по умолчанию), opus, haiku или полный id")
    sub = ap.add_subparsers(dest="cmd")
    t = sub.add_parser("test", help="прогнать тесты задачи")
    t.add_argument("problem")
    t.add_argument("--ref", action="store_true", help="прогнать эталонное решение")
    t.add_argument("--timeout", type=float, default=TIMEOUT)
    s = sub.add_parser("selftest", help="проверить все эталоны")
    s.add_argument("--stubs", action="store_true", help="проверить, что все заглушки падают")
    s.add_argument("--timeout", type=float, default=TIMEOUT)
    args = ap.parse_args()
    if args.cmd == "test":
        cmd_test(args)
    elif args.cmd == "selftest":
        cmd_selftest(args)
    else:
        if args.claude_model:
            coach.MODEL = args.claude_model
        serve(args.port, not args.no_browser)


if __name__ == "__main__":
    main()
