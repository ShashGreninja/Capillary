<div align="center">

<img src="share/capillary.svg" width="96" alt="">

# Capillary

**Claude Code and Codex in one terminal, on the subscriptions you already have. Written in [Blood](https://github.com/anomalyco/blood).**

[Install](#install) · [What it does](#what-it-does) · [Keys](#keys) · [Your subscriptions](#your-subscriptions) · [Benchmarks](BENCHMARKS.md) · [Known limits](#known-limits)

<a href="https://cdn.jsdelivr.net/gh/ShashGreninja/Capillary@ebee62b86b2eb84c491a12ca28d86fbf9e518f1e/share/media/capillary.mp4"><img src="share/media/preview.webp" width="800" alt="Capillary in 28 seconds: click to watch with sound"></a>

**[▶ Watch it with sound](https://cdn.jsdelivr.net/gh/ShashGreninja/Capillary@ebee62b86b2eb84c491a12ca28d86fbf9e518f1e/share/media/capillary.mp4)** (28 seconds, with some flashing)

</div>

## Why Capillary

You pay for two agents, and they have never met. When one is stuck or its plan runs out, you open the other and explain everything
again. In Capillary you press **Ctrl+T**, and the other agent carries on with the same task.

| Interface only, no agent started | Capillary | Claude Code | Codex |
| --- | ---: | ---: | ---: |
| **Start until a typed key shows** | **4.1 ms** | 1160 ms | 112 ms |
| **A key until it shows** | **0.7 ms** | 3.4 ms | **0.7 ms** |
| **Memory** | **5 MB** | 140 MB | 216 MB |
| **Size on disk** | **2.6 MB** | 312 MB | 303 MB |

Measured on one laptop. **This compares a part with a whole:** the real `claude` and `codex` still do the work underneath, so your
first answer does not come sooner. Claude Code's start also varies a lot. [BENCHMARKS.md](BENCHMARKS.md) has the method, the memory
with an agent running, and where Capillary loses.

## What it does

### Hand a live task to the other agent

<img src="share/media/handoff.png" width="800" alt="Claude adds a retry to fetch(), then Codex takes the task and writes a test for it">

**Ctrl+T**. The other agent is told what was said, done and changed since it last looked. Capillary puts this together itself, so it
costs nothing and works when a plan has run out. F4 shows it before it is sent. When a plan's limit is reached, Enter hands the task over.

### And the rest

<table>
<tr>
<td width="50%"><img src="share/media/ask.png" alt="Claude asks Codex for the worst bug in a file and reports its answer"><br><b>One asks the other</b><br>Either agent can give the other a subtask and use the answer. You are asked first. The helper is held to the same mode and cannot pass the work on.</td>
<td width="50%"><img src="share/media/undo.png" alt="A question: undo the changes of this turn?"><br><b>Undo a turn</b> · Ctrl+B<br>Takes back the file changes of the last turn; Ctrl+F puts them back. Kept apart from your project and its git history.</td>
</tr>
<tr>
<td><img src="share/media/think.png" alt="An opened thought above the agent's answer"><br><b>See them think</b> · Ctrl+O<br>Thinking is shown as it happens, then folds to one line. These are the programs' own summaries, not every thought.</td>
<td><img src="share/media/tasks.png" alt="A list of four tasks, searched by typing"><br><b>Up to eight tasks at once</b> · Ctrl+N, Ctrl+P<br>A second task in a folder can have a git worktree of its own. Closed tasks are saved, and <code>capillary -c</code> goes on with the last one.</td>
</tr>
<tr>
<td valign="top"><br><b>One setup for both</b> · F5<br>Skills, MCP servers and instructions (<code>CLAUDE.md</code>, <code>AGENTS.md</code>) that only one of them has are lent to the other for the session. Neither program's files are changed.</td>
<td valign="top"><br><b>You stay in charge</b> · Shift+Tab<br>Read only, Ask, Auto-edit and Plan work for both agents. Type while an agent works to steer it, Esc to stop it, Ctrl+K to stop one helper.</td>
</tr>
</table>

### Four colours of blood

<img src="share/media/themes.png" width="800" alt="The same task in Arterial, Venous, Plasma and Clot">

Arterial, Venous, Plasma and Clot. F2 goes to the next one.

## Install

You need Linux, git, and at least one of [Claude Code](https://claude.com/claude-code) and
[Codex](https://developers.openai.com/codex), signed in. To build it you also need [Blood](https://github.com/anomalyco/blood)
0.0.28, Clang and LLD. On Fedora:

```sh
sudo dnf install clang lld
git clone https://github.com/ShashGreninja/Capillary && cd Capillary
./build.sh
./install.sh            # for your user only; "./install.sh remove" undoes it
```

Then, in the folder you want to work in:

```sh
capillary
```

### Try it on Windows, with WSL2

**Not tested yet.** WSL2 runs a real Linux, so it should work as on Ubuntu. If you try it, please
[say how it went](https://github.com/ShashGreninja/Capillary/issues). You need WSL2 with Ubuntu 24.04 or newer; the Clang that
Ubuntu 22.04 brings is too old for Blood. In PowerShell, `wsl -l -v` shows whether you have version 2.

Do everything inside the Ubuntu terminal:

```sh
sudo apt update && sudo apt install git curl clang lld
curl -fsSL https://blood-lang.org/install.sh | sh        # Blood
export PATH="$HOME/.blood/bin:$PATH"
git clone https://github.com/ShashGreninja/Capillary && cd Capillary
./build.sh
./install.sh
```

Install Claude Code, Codex or both inside Ubuntu too, and sign in there. Copies installed in Windows are not enough. Then open a new
terminal, go to your project and run `capillary`.

- Keep projects in your Linux home folder, such as `~/projects`. Files under `/mnt/c` are much slower to reach.
- If Shift+Enter sends your message instead of starting a new line, use Ctrl+J.

## Keys

**?** shows this list inside Capillary. **F3** chooses the model and how hard it thinks.

<details>
<summary><b>All keys</b></summary>

| Keys | |
| --- | --- |
| Enter | Send. While an agent works, add to what it is doing |
| Shift+Enter, Ctrl+J | New line |
| Esc | Stop the agent |
| Ctrl+T | Give the task to the other agent |
| Ctrl+N | Start another task in this folder |
| Ctrl+P | All tasks, open and saved |
| Ctrl+Left, Ctrl+Right | Go to the next open task |
| F3 | Choose the model and how hard it thinks |
| F4 | What the other agent will be told |
| F5 | Plans, modes, skills, servers and instructions |
| Ctrl+D | All changes in the project |
| Ctrl+K | Helpers at work, to stop one |
| Ctrl+G | Finish a copy: apply its changes or discard them |
| / and @ | Commands and skills; files of the project |
| Shift+Tab | Read only, Ask, Auto-edit, Plan |
| Y, A, N | Answer: yes, always, no. Or type why not |
| Ctrl+B, Ctrl+F | Undo the last turn's changes, or put them back |
| Ctrl+O | Open or close all that agents did and thought; click for one |
| PgUp, PgDn, wheel | Look back |
| Up, Down | Things you said before |
| F2 | Next theme |
| ?, F1 | These keys. ? only while nothing is typed |
| Ctrl+C | Clear what you typed; twice to leave |

</details>

## Your subscriptions

Capillary starts the `claude` and `codex` programs you installed, unchanged, and talks to them over their own
JSON interfaces. They sign in, not Capillary: it never offers a login and never reads your tokens.

**Know the grey area.** Anthropic lets you sign in to Claude Code with your own plan, but tells developers of
other products to use API keys. Its terms do not clearly say what holds for a tool like this one, which runs on
your computer and drives the real program. If that worries you, set Claude Code up with an API key; Capillary
works the same. This is not legal advice, and either company can change its terms.

## Known limits

- Reaching a plan's limit is tested with recorded messages, not with a plan that really ran out.
- Lent MCP servers are tested in both directions with a small server of our own. Servers reached over the network,
  and those with a login, have not been tried.
- Only Fedora has been tried. macOS and [WSL2](#try-it-on-windows-with-wsl2) have not, and Windows without WSL is not supported.
- Tested with Claude Code 2.1.358 and Codex 0.180.0. Codex calls its interface experimental, so an update may
  break something here.

<details>
<summary><b>Good to know: modes, undo, trust, secrets and what is saved</b></summary>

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

</details>

<details>
<summary><b>How it is put together</b></summary>

| | |
|---|---|
| `event` | What an agent can tell Capillary, whichever program it runs in |
| `claude`, `codex` | Each program's messages, turned into those events and back |
| `task`, `talk`, `handoff` | What happens in a task. No files, no processes: every change returns what to do |
| `link` | Threads that each run one program and carry lines to and from it |
| `setup`, `shots`, `tree`, `store`, `programs` | Shared setup, undo, worktrees, saved tasks, finding programs |
| `page`, `screen`, `sheets`, `theme` | Layout and drawing |
| `main`, `desk` | Keys, and carrying out what `task` returns |

There is no C and there are no scripts in the program itself.

</details>

## Tests

```sh
blood test                     # uses no plan
```

## Credits

The sessions in the video and pictures are real, with the waits cut and the plan usage blanked. The video's music was made for it.
Capillary is an independent project, not affiliated with Anthropic or OpenAI. Its sibling is [Artery](https://github.com/ShashGreninja/Artery), a web browser.

[MIT](LICENSE)
