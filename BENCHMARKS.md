# Benchmarks

Capillary against the interfaces that Claude Code and Codex bring themselves. Measured on 31 December 2026.
Medians, with the lowest and highest value in brackets. Lower is better. **Bold** is the best in each row.

| | Capillary | Claude Code | Codex |
| --- | ---: | ---: | ---: |
| Start until a typed key shows | **3.7 ms** (3.0–4.0) | 608 ms (518–714) | 113 ms (105–119) |
| A key until it shows | **0.4 ms** (0.1–0.9) | 2.8 ms (1.4–6.6) | 0.6 ms (0.3–617) |
| Memory, interface only, no agent started | **5 MB** | 142 MB | 216 MB |
| Size on disk | **2.6 MB** | 312 MB | 303 MB |

Memory once the agent underneath runs, everything counted:

| | In Capillary | In its own interface |
| --- | ---: | ---: |
| Claude Code | **129 MB** (129–130) | 142 MB (141–143) |
| Codex | **170 MB** (170–170) | 216 MB (216–219) |

## Read this before the numbers above

- **Capillary is only the front.** Claude Code and Codex contain their agent; Capillary starts one of them when you
  first need it. The rows for start, memory without an agent and size compare a part with a whole.
- **The wait moves, it does not vanish.** The first time you use an agent it needs 0.75 s (0.74–1.7) for Claude and
  0.88 s (0.57–1.9) for Codex to be ready. You can type meanwhile, but the first answer does not come sooner than in
  the programs' own interfaces.
- **With both agents running, Capillary needs more memory** than either program alone, about as much as both.
- **Models take seconds.** Next to that, no one will feel 0.4 ms against 2.8 ms.

## Where it loses

- The first use of an agent, as above: for Claude 0.75 s, when Claude Code's own interface takes 0.61 s until you can type.
- Features. Both programs' own interfaces do much that Capillary does not.

## Long conversations

With a saved conversation of 5,000 entries, Capillary starts and shows its end in 25 ms (19–27). A key takes 0.6 ms
and a page up 0.8 ms, and it uses 10 MB. The other two are not in this comparison: they could not be given the same
conversation without a model.

## How it was measured

- `bench/bench.py`, 10 rounds after one that does not count, the three programs in turn. 5 rounds for the rows with
  an agent underneath and for the long conversation.
- Each program ran in a pseudo terminal of 120 × 40 with an empty configuration and a key that is not real. Nothing
  reached a model. Real settings, with their servers and hooks, make all of them slower.
- "Shows" means that the character came out of the program. Drawing it is up to your terminal, and is the same for all.
- Memory is what the processes have for themselves, plus every file they map, counted once.
- One of Codex's 100 keys took 617 ms. In earlier runs Claude Code sometimes needed 4 to 8 s to start,
  in its own interface, on its own and under Capillary alike. The cause was not found; it did not happen in this run.
- Claude Code 2.1.358, Codex 0.180.0, Blood 0.0.28, Fedora with Linux 7.3.10, Intel i7-13645HX.
