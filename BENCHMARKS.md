# Benchmarks

Capillary against the interfaces that Claude Code and Codex bring themselves. Measured on 31 December 2026.
Medians, with the lowest and highest value in brackets. Lower is better. **Bold** is the best in each row.

| | Capillary | Claude Code | Codex |
| --- | ---: | ---: | ---: |
| Start until a typed key shows | **4.1 ms** (3.6–4.5) | 1160 ms (490–7498) | 112 ms (109–119) |
| A key until it shows | **0.7 ms** (0.5–0.9) | 3.4 ms (1.5–6.3) | **0.7 ms** (0.4–612) |
| Memory, interface only, no agent started | **5 MB** | 140 MB | 216 MB |
| Size on disk | **2.6 MB** | 312 MB | 303 MB |

Memory once the agent underneath runs, everything counted:

| | In Capillary | In its own interface |
| --- | ---: | ---: |
| Claude Code | **129 MB** (128–130) | 140 MB (138–143) |
| Codex | **171 MB** (170–171) | 216 MB (213–223) |

## Read this before the numbers above

- **Claude Code's start varies a lot.** In spells it needs 4 to 8 s: in its own interface, on its own without one, and
  under Capillary alike. This run had such a spell. An earlier run had none, and its medians were 0.6 s for the
  interface and 0.75 s until ready under Capillary. The cause was not found.
- **Capillary is only the front.** Claude Code and Codex contain their agent; Capillary starts one of them when you
  first need it. The rows for start, memory without an agent and size compare a part with a whole.
- **The wait moves, it does not vanish.** The first time you use an agent it needs 1.7 s (0.75–6.9) for Claude and
  0.7 s (0.5–1.8) for Codex to be ready. You can type meanwhile, but the first answer does not come sooner than in
  the programs' own interfaces.
- **With both agents running, Capillary needs more memory** than either program alone. This follows from the table; it was not measured.
- **Models take seconds.** Next to that, no one will feel 0.7 ms against 3.4 ms.

## Where it loses

- The first use of an agent, as above. Until it is ready, Capillary has nothing to show for its own quick start.
- Typing: Codex is just as quick.
- Features. Both programs' own interfaces do much that Capillary does not.

## Long conversations

With a saved conversation of 5,000 entries, Capillary starts and shows its end in 22 ms (14–24). A key takes 0.6 ms
and a page up 0.8 ms, and it uses 10 MB. While a reply streams in at 100 pieces a second, a key still takes 0.6 ms
and Capillary uses 4 % of one processor core; a stand-in for Claude Code sent that reply.
The other two are not in this comparison: they could not be given the same conversation without a model.

## How it was measured

- `bench/bench.py`, 10 rounds after one that does not count, the three programs in turn. 5 rounds for the rows with
  an agent underneath and for the long conversation, 3 for streaming.
- Each program ran in a pseudo terminal of 120 × 40 with an empty configuration and a key that is not real. Nothing
  reached a model. With real settings, servers and hooks the numbers will differ.
- "Shows" means that the character came out of the program. Drawing it is up to your terminal, and is the same for all.
- Memory is what the processes have for themselves, plus every file they map, counted once.
- One of Codex's 100 keys took 612 ms. All others stayed under 50 ms.
- Claude Code 2.1.358, Codex 0.180.0, Blood 0.0.28, Fedora with Linux 7.3.10, Intel i7-13645HX.
