#!/usr/bin/env python3
"""Compares Capillary's interface with Claude Code's and Codex's own. Linux only.

Each program runs in a pseudo terminal of its own, with an empty configuration and a key that is not
real, so nothing here reads your settings, uses your plan or reaches a model.

    bench/bench.py [ROUNDS]        prints a table and writes bench/results/latest.json
"""
import fcntl, json, os, pty, re, select, shutil, signal, statistics, struct, subprocess, sys, tempfile, termios, time

HERE = os.path.dirname(os.path.abspath(__file__))
CAPILLARY = os.path.join(HERE, "..", "build", "capillary")
MARK = "§"  # Nothing on any of the screens contains it, so seeing it means a key was drawn.
ESCAPES = re.compile(rb"\x1b(?:\[[0-9;:?<>=!]*[ -/]*[@-~]|\][^\x07\x1b]*(?:\x07|\x1b\\)|[PX^_][^\x1b]*\x1b\\|[ -/]*[0-~])")
# What a terminal answers when it is asked what it is. Some programs wait for this.
ANSWERS = [(b"\x1b[c", b"\x1b[?62;22c"), (b"\x1b[0c", b"\x1b[?62;22c"), (b"\x1b[6n", b"\x1b[1;1R"), (b"\x1b[?u", b"\x1b[?0u"),
           (b"\x1b]10;?", b"\x1b]10;rgb:eeee/eeee/eeee\x1b\\"), (b"\x1b]11;?", b"\x1b]11;rgb:1111/1111/1111\x1b\\")]

class Screen:
    def __init__(self, args, env, cwd):
        self.pid, self.fd = pty.fork()
        if self.pid == 0:
            os.chdir(cwd); os.execvpe(args[0], args, env)
        fcntl.ioctl(self.fd, termios.TIOCSWINSZ, struct.pack("HHHH", 40, 120, 0, 0))
        self.seen = b""
    def read(self, wait):
        """Reads what is there within `wait` seconds, and answers the terminal's part."""
        if not select.select([self.fd], [], [], wait)[0]: return b""
        try: data = os.read(self.fd, 1 << 16)
        except OSError: return b""
        for asked, answer in ANSWERS:
            if asked in data: os.write(self.fd, answer)
        self.seen = (self.seen + data)[-(1 << 18):]
        return data
    def drain(self, quiet=0.15, most=3.0):
        end = time.perf_counter() + most
        while time.perf_counter() < end and self.read(quiet): pass
    def until_mark(self, limit):
        """Seconds until a typed mark is on the screen."""
        t0 = time.perf_counter(); got = b""
        while time.perf_counter() - t0 < limit:
            got += self.read(0.02)
            if MARK.encode() in ESCAPES.sub(b"", got): return time.perf_counter() - t0
        return None
    def write(self, text): os.write(self.fd, text.encode())
    def tree(self):
        kids = {}
        for p in filter(str.isdigit, os.listdir("/proc")):
            try: kids.setdefault(int(open(f"/proc/{p}/stat").read().rsplit(")", 1)[1].split()[1]), []).append(int(p))
            except OSError: pass
        out, todo = [], [self.pid]
        while todo: p = todo.pop(); out.append(p); todo += kids.get(p, [])
        return out
    def close(self):
        for p in reversed(self.tree()):
            try: os.kill(p, signal.SIGKILL)
            except OSError: pass
        os.close(self.fd); os.waitpid(self.pid, 0)

def memory(pids):
    """Memory in MB as if nothing else on the computer ran the same programs: what each process has
    for itself, and every file it maps counted once. (Dividing shared pages among all who use them
    would flatter programs that happen to run elsewhere too.)"""
    own, files = 0, {}
    for p in pids:
        try: text = open(f"/proc/{p}/smaps").read()
        except OSError: continue
        here = {}
        for m in re.finditer(r"^[0-9a-f]+-[0-9a-f]+ \S+ \S+ (\S+) (\d+).*\n((?:[A-Z]\w*:.*\n)+)", text, re.M):
            get = lambda k: int(re.search(rf"^{k}:\s+(\d+)", m[3], re.M)[1])
            rss, private = get("Rss"), get("Anonymous")
            own += private
            if m[2] != "0": here[(m[1], m[2])] = here.get((m[1], m[2]), 0) + rss - private
            else: own += rss - private
        for f, kb in here.items(): files[f] = max(files.get(f, 0), kb)
    return (own + sum(files.values())) / 1024

def start(args, env, cwd):
    """Starts a program and types until a key shows. Returns it and how long that took."""
    t0 = time.perf_counter(); s = Screen(args, env, cwd)
    # The terminal's own echo would show the mark before the program does.
    mode = termios.tcgetattr(s.fd); mode[3] &= ~termios.ECHO; termios.tcsetattr(s.fd, termios.TCSANOW, mode)
    got = b""; typed = 0
    while time.perf_counter() - t0 < 20:
        if time.perf_counter() - typed > 0.02: s.write(MARK); typed = time.perf_counter()
        got += s.read(0.005)
        if MARK.encode() in ESCAPES.sub(b"", got): return s, time.perf_counter() - t0
    sys.exit(f"{args[0]} never showed a key. Its screen:\n" + ESCAPES.sub(b" ", s.seen).decode(errors="replace")[-1500:])

def main():
    rounds = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    root = tempfile.mkdtemp(prefix="capillary-bench-")
    try: run(rounds, root)
    finally: shutil.rmtree(root, ignore_errors=True)

def run(rounds, root):
    work = f"{root}/project"; os.makedirs(work); subprocess.run(["git", "init", "-q", work], check=True)
    for d in ("claude", "codex", "data/capillary/tasks", "home"): os.makedirs(f"{root}/{d}")
    key = "sk-ant-not-a-real-key-000000000000000000000000"
    json.dump({"hasCompletedOnboarding": True, "theme": "dark", "customApiKeyResponses": {"approved": [key[-20:]], "rejected": []},
               "projects": {work: {"hasTrustDialogAccepted": True, "hasCompletedProjectOnboarding": True}}}, open(f"{root}/claude/.claude.json", "w"))
    json.dump({"OPENAI_API_KEY": "sk-not-a-real-key"}, open(f"{root}/codex/auth.json", "w"))
    open(f"{root}/codex/config.toml", "w").write(f'[projects."{work}"]\ntrust_level = "trusted"\n')
    open(f"{root}/data/capillary/trusted", "w").write(work + "\n")
    env = {k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE", "ANTHROPIC", "OPENAI", "CODEX", "AI_AGENT"))}
    env |= {"TERM": "xterm-256color", "COLORTERM": "truecolor", "CLAUDE_CONFIG_DIR": f"{root}/claude", "ANTHROPIC_API_KEY": key,
            "HOME": f"{root}/home", "CODEX_HOME": f"{root}/codex", "XDG_DATA_HOME": f"{root}/data", "DISABLE_AUTOUPDATER": "1", "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1"}
    programs = {"Capillary": [CAPILLARY], "Claude Code": ["claude"], "Codex": ["codex"]}
    out = {n: {"start_ms": [], "key_ms": [], "own_mb": [], "tree_mb": []} for n in programs}
    for r in range(rounds + 1):
        for name, args in programs.items():
            s, took = start(args, env, work); s.drain()
            if r > 0:  # The first round only fills the disk cache.
                o = out[name]; o["start_ms"].append(took * 1000)
                for _ in range(10):
                    s.drain(0.03, 0.5); s.write(MARK); d = s.until_mark(2)
                    if d: o["key_ms"].append(d * 1000)
                t = s.tree(); o["own_mb"].append(memory([s.pid])); o["tree_mb"].append(memory(t))
            s.close()
    # The same with an agent running underneath: F3 starts it to ask for its models, which costs nothing.
    for side, keys in (("Claude", ""), ("Codex", "\x14")):
        o = out[f"Capillary with {side}"] = {"ready_ms": [], "own_mb": [], "tree_mb": []}
        for _ in range(5):
            s, _ = start([CAPILLARY], env, work); s.write("\x03"); s.drain()
            s.write(keys); s.drain(); s.seen = b""; t0 = time.perf_counter(); s.write("\x1b[13~")
            # The agent is ready when its models are listed.
            while time.perf_counter() - t0 < 15 and not re.search(rb"(?i)opus|gpt-", ESCAPES.sub(b"", s.seen)): s.read(0.01)
            if time.perf_counter() - t0 >= 15: sys.exit(f"{side} never listed its models.")
            o["ready_ms"].append((time.perf_counter() - t0) * 1000)
            end = time.time() + 2
            while time.time() < end: s.read(0.1)
            o["own_mb"].append(memory([s.pid])); o["tree_mb"].append(memory(s.tree())); s.close()
    # A very long conversation, which only Capillary can be given without a model.
    entry = lambda i: ({"kind": "You", "side": "Claude", "text": f"Question {i}"} if i % 5 == 0 else
        {"kind": "Deed", "side": "Claude", "text": "some output\n" * 20, "act": {"id": f"d{i}", "verb": "Run", "target": f"make step-{i}"}} if i % 5 < 3 else
        {"kind": "Reply", "side": "Claude", "text": f"Step {i} **works**. Here is why, in `main.c`:\n\n- one reason that takes a good part of a line to tell\n- another\n\n```c\nint x = {i};\n```\n"})
    blank = {"session": "", "model": "", "effort": "", "told": 0}
    json.dump([entry(i) for i in range(5000)], open(f"{root}/data/capillary/tasks/1-a.talk", "w"))
    json.dump({"version": 1, "id": "1-a", "title": "long", "folder": work, "changed": 1, "side": "Claude", "mode": "Ask", "claude": blank, "codex": blank, "shots": []},
              open(f"{root}/data/capillary/tasks/1-a.card", "w"))
    o = out["Capillary, 5,000 entries"] = {"start_ms": [], "key_ms": [], "page_ms": [], "own_mb": []}
    for _ in range(5):
        s, took = start([CAPILLARY, "-c"], env, work); s.drain(); o["start_ms"].append(took * 1000)
        if b"works" not in s.seen: sys.exit("The long conversation did not open.")
        for _ in range(10):
            s.drain(0.03, 0.5); s.write(MARK); d = s.until_mark(2)
            if d: o["key_ms"].append(d * 1000)
        for _ in range(10):
            s.drain(0.03, 0.5); t0 = time.perf_counter(); s.write("\x1b[5~")
            if s.read(2): o["page_ms"].append((time.perf_counter() - t0) * 1000)
        o["own_mb"].append(memory([s.pid])); s.close()
    print(f"{'':28}{'start ms':>22}{'agent ready ms':>24}{'key ms':>22}{'page ms':>22}{'own MB':>20}{'all MB':>20}")
    for name, o in out.items():
        row = f"{name:28}"
        for k, w in (("start_ms", 18), ("ready_ms", 20), ("key_ms", 18), ("page_ms", 18), ("own_mb", 16), ("tree_mb", 16)):
            v = o.get(k); row += (f"{statistics.median(v):.1f} ({min(v):.1f}–{max(v):.1f})" if v else "–").rjust(w + 4)
        print(row)
    os.makedirs(f"{HERE}/results", exist_ok=True)
    json.dump({"rounds": rounds, "date": time.strftime("%Y-%m-%d"), "results": out}, open(f"{HERE}/results/latest.json", "w"), indent=1)

main()
