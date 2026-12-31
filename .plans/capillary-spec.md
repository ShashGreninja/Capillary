# Capillary: coding harness spec

Date: 2026-12-31. Source: interview with the user. Items marked *(assumed)* were not asked and are my defaults.

## Goal

A fast, good-looking full-screen terminal harness, written in Blood (`anomalyco/blood` 0.0.28), that runs both
Claude Code and Codex on the user's existing subscriptions. Its two reasons to exist are a nicer, faster interface
and moving a live task from one model to the other. It is open source for others and a showcase of Blood.

## Decisions

| Topic | Decision |
|---|---|
| Name | `capillary`, also the command |
| Agent loop | Claude Code and Codex run it, with their own tools. Capillary handles sessions, display, approvals and routing |
| Claude access | Drives the user's installed, unmodified `claude`. Never offers login, never reads or stores tokens |
| Interface | Full-screen terminal, on Blood's `tui` package |
| Main screen | Calm single-column transcript; tool calls fold to one line; a key opens the full diff |
| Look | Artery's family: Arterial (default), Venous, Plasma (light), Clot (near-black) |
| Switching models | Manual at any time. The handoff is built by capillary, with no model call |
| Plan limit reached | Stop and offer to continue on the other model with one key. Never automatic |
| Permissions | Shared modes mapped to each CLI, with the mapping visible |
| Skills, MCP, instructions | Bridged for the session. Neither CLI's config files are edited |
| Delegation | Asks the first time in a session, then can be trusted |
| Second session, same folder | Suggest a git worktree; sharing the folder is one key away |
| Build order | Everything below, before the user tries it |
| Test usage | Mostly replayed recordings; short real calls on the cheapest models |
| Showcase | Honest benchmarks, including where capillary loses |
| Publishing | Local git only, in `~/Projects/capillary`. Clean commits that read as a person's. Nothing is pushed |

## How it connects

- **Claude:** one long-lived `claude -p` process per session, with streaming JSON in and out and partial messages on.
  Approvals come back to capillary as the host.
- **Codex:** `codex app-server` over stdio, using threads, turns, steering, interrupts, approvals, rate limits and skills.
- Each connection turns its CLI's messages into one shared event type. The interface only sees that type.
- Unknown messages are ignored, never fatal: both protocols change, and Codex marks its app server experimental. They are not
  logged, because they can hold private text.
- A CLI that crashes ends its turn with a clear message. The session stays open and can resume.

### Must be proven before building on it
1. Claude's stdin message format and its approval request and reply format. The page I checked doesn't document them.
2. Stopping a Claude turn without losing the session, and whether a message sent mid-turn steers it or waits.
3. Whether Claude reports plan usage and reset times in a form capillary can read.
4. Blood's `tui` package with fast streaming, long transcripts and wide characters.

If one fails, the feature falls back as described below or is documented as missing. It is not faked.

## Features

### Conversation
- Streaming replies with readable Markdown and code blocks.
- Folded tool calls show the action, target and result. Expand one or all.
- Type while it works: Enter queues or steers, depending on what the CLI allows, and the screen says which. Escape stops the turn.
- Multi-line input, input history, `@` to mention files, `/` for commands and skills *(details assumed)*.
- All model and command output is stripped of terminal control codes before display.

### Switching models
- One key switches. The next message goes to the other model with a handoff prepended.
- The handoff holds the user's messages, replies, files changed, commands run with their outcome, and the current
  git diff, trimmed to a size budget. Newest material and the user's own words are kept first *(assumed)*.
- Going back to a model resumes its earlier conversation and sends only what happened since *(assumed)*.
- The handoff can be viewed before it is sent *(assumed)*.

### Permissions

| Mode | Claude Code | Codex |
|---|---|---|
| Read only | `manual`; capillary refuses edits and commands that ask | Read-only sandbox, no approvals |
| Ask (default) | `manual`; capillary shows each request | Workspace-write sandbox, asks before all but harmless commands. With a read-only sandbox it asked twice for each |
| Auto-edit | `acceptEdits` | Workspace-write sandbox, asks to go further |

- These are close, not identical. Claude also follows the user's own allow rules, and Codex enforces its sandbox. The mode screen says so.
- No mode bypasses all checks *(assumed)*.
- Approval choices: once, for this session, or no with a reason.
- Headless Claude skips its folder trust question, so capillary asks once per folder before starting either CLI there.

### Sessions
- Saved and searchable by project, with both models' halves intact. Resume restores both.
- Stored in `~/.local/share/capillary`, readable only by the user *(assumed)*.
- Several sessions run side by side. A key moves between them, and a mark shows which need attention.
- When a worktree session finishes, show its diff and offer to apply or discard it. Discarding asks first.

### Undo
- A snapshot before each turn, kept outside the project and separate from its git history.
- Undo restores project files to that point and can itself be undone *(assumed)*.
- Files ignored by git are not covered. Neither are effects outside the project. The confirmation says so.
- If another session or the user has since changed the same files, capillary shows them and asks.

### Usage
- Plan used and reset time for each model, where the CLI reports it. Otherwise "not reported", never a guess.

### Shared setup
- Reads both CLIs' skills, MCP servers and instruction files (`CLAUDE.md`, `AGENTS.md`) and gives each model what it lacks.
- A setup screen lists each item, its source, and which models have it.
- MCP servers with their own login may need it once per CLI.
- MCP secrets are passed through without being shown, logged or saved.

### Agent control
- Subagents appear nested in the transcript with their task and progress. They can be stopped where the CLI allows it.
- Model, reasoning effort and plan mode can be set per session or per message.
- **Delegation:** each model gets a tool that hands a subtask to the other. It works in the same folder while the parent
  waits, never has more permission than the parent, and cannot delegate again. It can be stopped.

## Requirements for others

- First run checks for Blood's needs, both CLIs, their versions and sign-in state, and gives the command to fix each.
- Works with only one CLI installed; switching and delegation are then hidden *(assumed)*.
- The README states the policy grey area plainly: Anthropic allows people to sign in to the unmodified program with their own
  plan, but tells developers of third-party products to use API keys, and does not clearly address a local tool like this.
  An API key set up in Claude Code works too.
- Linux is tested. macOS is listed as untested. Windows is out of scope *(assumed)*.
- MIT licence, as with Artery *(assumed)*. Per-user install script that can also remove everything it added.

## Showcase

Measured against Claude Code's and Codex's own interfaces, with medians and spread:

- Time until the user can type.
- Memory of capillary itself, and of the whole process tree with the CLI underneath. Both are always reported together.
- Delay from key press to screen.
- Scrolling and streaming in a very long transcript.

Capillary runs those CLIs, so its total memory cannot beat theirs by much and may be worse. The results say so.
No C and no scripts in the app itself. Test and benchmark tooling may use scripts *(assumed)*.

## Order of work

1. Prove the four unknowns and record short real sessions as test data.
2. Shared event type, both connections, and tests that replay the recordings.
3. Interface: transcript, input, approvals, stop and steer, themes.
4. Switching, saved sessions, limit offer, usage.
5. Undo, parallel sessions, worktrees.
6. Shared setup, subagents, model controls, delegation.
7. First-run checks, install script, README, benchmarks.

Each step is one or more commits with passing tests.

## Done when

- A real task starts on Claude, moves to Codex, moves back, and finishes with context intact.
- Approvals, stop, resume, undo and delegation each pass a real check on both models.
- `blood check`, `blood test` and `blood lint` pass.
- Benchmarks are measured on this machine and written up.
- Anything missing or unproven is listed in the README.

## Later

Models reviewing each other's work, parallel attempts at one task, images in the prompt, macOS testing, publishing.
