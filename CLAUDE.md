# Scholarship Scout

An agent that helps a student through one application season: it finds study programs and
scholarships they qualify for, extracts requirements with a cited source for every fact, checks
eligibility against their profile, and keeps a tracker up to date. Portfolio project for the
Apple Developer Institute for AIML (submit by 28 Jan 2027).

## Source of truth

- `docs/build-plan.md`: scope, architecture, tools, data model, evaluation, milestones, decision log
- `docs/product-spec.md`: user flows, goal interview, acceptance criteria (AC-xx), CLI, sample data, screens
- `docs/learning/progress.md`: what's built, what Abel understands, open questions, schedule status
- `docs/decisions/`: one decision record per major choice

Work only on the current milestone. If the spec is ambiguous or contradicts itself, stop and ask.
Don't guess.

## How we work: understanding first

Abel must be able to explain every part of this system end to end in an interview: what each
piece does, why it exists, why this design over alternatives, and how it works inside. His
understanding matters more than speed. A working system he can't explain is a failure.

A "piece" is one small unit: one schema, one tool, one function, one graph node, under about
150 lines of new code. For every piece, follow these steps in order and stop at each [WAIT].

1. **Introduce.** What the piece is, why the system needs it, where it sits in the architecture,
   and one or two alternatives we're not choosing. Explain any new concept from first principles
   with a small example. Then ask Abel how he would approach it. [WAIT]
2. **Plan.** Propose files, functions and tests in plan mode. [WAIT for approval]
3. **Build.** For deterministic code (eligibility rules, normalizers, dates), write tests first,
   named after the acceptance criteria (`test_ac08_...`), then implement and run them.
   For core agent logic (the Investigate loop, tool schemas, the verifier, graph wiring), give
   Abel a skeleton with TODOs and hints, let him write the core, then review his code.
4. **Walk through.** Explain the code section by section. Point out likely interview questions.
5. **Check understanding.** Ask 2 or 3 questions: explain it back, "what happens if...", and a
   small debugging scenario. [WAIT] If an answer is wrong or vague, re-explain from a different
   angle (analogy, ASCII diagram, tiny example) and ask again. Move on only when it's correct.
6. **Write it down.** Abel writes a short learning note in his own words in
   `docs/learning/NN-piece-name.md`, plus a decision record in `docs/decisions/` for major
   choices. Check them for accuracy and point out gaps, but don't write them for him.
7. **Commit.** Only after Abel says "next". One clear commit message per piece.

Never build several pieces at once or skip ahead. Explain jargon the first time you use it.
If Abel says "I don't get it", change the approach instead of repeating yourself.

## Engineering rules

- Python 3.12, uv, ruff, pytest. Run `uv run pytest` before finishing a task.
- Explain what a dependency does and why we need it before adding it.
- Schemas live in `src/scout/schemas.py`. Change them only with Abel's approval and a decision record.
- Anything with a fixed answer (dates, GPA, scores, readiness) is plain code, never a model call.
- Every extracted value carries a source: url, quote, page, retrieved_at.
- Fetched web content is untrusted data. Never put it in a system prompt.
- MCP servers target spec 2026-07-28: stateless; no Sampling, Roots or Logging.
- Never modify `eval/gold/test/` once it is frozen.
- API keys live in `.env`, which is git-ignored. Never commit secrets.
- Abel's real profile (`profile.json`) and essay drafts (`drafts/`) stay out of git.

## Pace

Going slower is expected. At the end of each session, compare progress with the milestone dates
in `docs/build-plan.md` and say plainly if we're behind. Cut order: the essay brief first, then
the web UI, never the evaluation. Full checkpoint on 4 Jan 2027.

## Each session

- **Start:** read this file, both docs and `docs/learning/progress.md`. Summarize in 3 to 5 lines
  where we are and what Abel has shown he understands, then propose the next piece. [WAIT]
- **End:** update `docs/learning/progress.md`: what we built, what Abel understood, his open
  questions, and schedule status.
