# Capillary

One terminal for Claude Code and Codex. It runs both on the subscriptions you already have, and moves a
live task from one to the other without losing the thread. Written in [Blood](https://github.com/anomalyco/blood).

```
  ▌ What is the codeword of this project? Then edit hello.py so greet returns "hey".
  ✓ Read hello.py
  ✓ Edit hello.py
  The codeword is HERON. I changed greet in hello.py to return "hey".
  ── Codex has the task ──
  ▌ Now add a line # done at the end.
  ◌ Run printf '\n# done\n' >> hello.py
  Codex asks to run:
  printf '\n# done\n' >> hello.py
  Y  yes     A  this command this session     N  no     or type why not
```

## What it does

- **Hands tasks over.** Ctrl+T gives the task to the other agent. It is told what was said, done and changed
  since it last looked. Capillary puts this together itself, so it costs nothing and works when a plan has run
  out. F4 shows it before it is sent. When a plan's limit is reached, Enter hands the task over.
- **Lets one ask the other.** Either agent can hand a subtask to the other and use the answer. You are asked
  first. The helper is held to the same mode as the agent that asked, and cannot pass the work on.
- **Shares your setup.** Skills, MCP servers and instructions (`CLAUDE.md`, `AGENTS.md`) that only one of them
  has are lent to the other for the session. Neither program's files are changed. F5 lists what came from where.
- **Undoes turns.** Ctrl+B takes back the file changes of the last turn, Ctrl+F puts them back. The pictures
  this needs are kept apart from your project and its git history.
- **Runs up to eight tasks at once.** A second task in a folder can have a git worktree of its own, to apply or
  discard with Ctrl+G. Closed tasks are saved; Ctrl+P finds them, and `capillary -c` goes on with the last one.
- **Shows its thinking.** While an agent thinks you see for how long, and what it tells about it. Afterwards that folds to one
  line; click it or press Ctrl+O to read it. These are the programs' own summaries, not every thought.
- **Keeps you in charge.** Type while an agent works to steer it, Esc to stop it, Ctrl+K to stop one helper.
  Questions show what would change. Read only, Ask, Auto-edit and Plan work for both agents.

Press `?` to see all keys. F3 chooses the model and how hard it thinks.

## Get started

You need Linux, git, and at least one of [Claude Code](https://claude.com/claude-code) and
[Codex](https://developers.openai.com/codex), signed in. To build it you also need
[Blood](https://github.com/anomalyco/blood) 0.0.28, `clang` and `lld`.

```sh
./build.sh
./install.sh        # puts it in ~/.local/bin and checks what is missing
capillary           # in the folder you want to work in
```

`./install.sh remove` takes it out again and tells you where your saved tasks are.

## Your subscriptions

Capillary starts the `claude` and `codex` programs you installed, unchanged, and talks to them over their own
JSON interfaces. They sign in, not Capillary: it never offers a login and never reads your tokens.

**Know the grey area.** Anthropic lets you sign in to Claude Code with your own plan, but tells developers of
other products to use API keys. Its terms do not clearly say what holds for a tool like this one, which runs on
your computer and drives the real program. If that worries you, set Claude Code up with an API key; Capillary
works the same. This is not legal advice, and either company can change its terms.

## Good to know

- **Modes are close, not the same.** Claude Code also follows your own allow rules, and Codex shuts commands in a
  sandbox. F5 shows what each mode means for each.
- **Undo has limits.** It covers this folder, without files that git ignores. It cannot take back what a command
  did elsewhere. It is off in your home folder and at `/`.
- **You are asked to trust a folder once.** Claude Code skips that question when another program runs it, so
  Capillary asks for both. Servers in a project's `.mcp.json` are lent to Codex only if you agreed to them in
  Claude Code.
- **Secrets in MCP settings** go to the other program over a pipe. They are not shown, saved, or put in its arguments.
- **Some servers stay where they are:** those from Claude Code plugins and claude.ai connectors, and `sse` servers,
  which Codex cannot use. Servers with a login of their own may ask for it once per program.
- **What is saved** is in `~/.local/share/capillary`, which only you can read. It holds your conversations,
  including what commands printed.

## Not proven

- Reaching a plan's limit is tested with recorded messages, not with a plan that really ran out.
- Lent MCP servers are tested in both directions with a small server of our own. Servers reached over the network,
  and those with a login, have not been tried.
- macOS has not been tried. Windows is not supported.
- Tested with Claude Code 2.1.358 and Codex 0.180.0. Codex calls its interface experimental, so an update may
  break something here.

## How fast it is

[BENCHMARKS.md](BENCHMARKS.md) compares it with both programs' own interfaces, and says what the comparison does not show.

## How it is built

| | |
|---|---|
| `event` | What an agent can tell Capillary, whichever program it runs in |
| `claude`, `codex` | Each program's messages, turned into those events and back |
| `task`, `talk`, `handoff` | What happens in a task. No files, no processes: every change returns what to do |
| `link` | Threads that each run one program and carry lines to and from it |
| `setup`, `shots`, `tree`, `store`, `programs` | Shared setup, undo, worktrees, saved tasks, finding programs |
| `page`, `screen`, `sheets`, `theme` | Layout and drawing |
| `main`, `desk` | Keys, and carrying out what `task` returns |

There is no C and there are no scripts in the program itself. `blood test` runs the tests, which use no plan.

MIT licence.
