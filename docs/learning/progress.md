# Progress

## Status

- Current milestone: Week 2 (8 to 14 Dec 2026): MCP servers and baselines (pieces 1–3 from week 1 still finishing)
- Current piece: **5 of ~38**, EligibilityResult + ReadinessItem schemas
- Learning notes 01–04 are written and waiting on Abel (homework + own-words); Claude reviews them together
- Project started: 5 Dec 2026

## Roadmap

Estimated from `build-plan.md`; pieces may merge or split. Status: ✅ committed · 🔨 in progress or built, not committed · ⬜ not started.
Kept current by the `progress-update` skill; a Stop hook (`.claude/hooks/progress-check.sh`) blocks
finishing a turn when `src/` or `tests/` changed but this file didn't.

| Week | # | Piece | Kind | Status |
|---|---|---|---|---|
| 1 (1–7 Dec) | 1 | Project setup: uv, ruff, pytest | config | ✅ |
| | 2 | Source + Requirement schemas | schema | ✅ |
| | 3 | Program schema (deadlines, funding, essay prompts, each with a source) | schema | ✅ |
| 2 (8–14 Dec) | 4 | Profile + Goal schemas | schema | ✅ |
| | 5 | EligibilityResult + ReadinessItem schemas | schema | ⬜ |
| | 6 | `fetch_page`: URL → clean text, links, content hash | tool | ⬜ |
| | 7 | Page cache, robots.txt check, rate limiting | tool | ⬜ |
| | 8 | `read_pdf`: text with page numbers | tool | ⬜ |
| | 9 | `search` (Tavily, links only) | tool | ⬜ |
| | 10 | scout-web MCP server: wire up tools 6–9 | MCP | ⬜ |
| | 11 | Tracker storage (SQLite) | storage | ⬜ |
| | 12 | scout-tracker MCP server | MCP | ⬜ |
| | 13 | LLM client: the one place model calls happen, plus the Haiku vs DeepSeek bake-off | agent | ⬜ |
| | 14 | Baseline A: one LLM call | eval | ⬜ |
| | 15 | Baseline B: fixed pipeline | eval | ⬜ |
| | 16 | Eval harness: field-accuracy scoring | eval | ⬜ |
| 3 (15–21 Dec) | 17 | Goal interview (plain code) | CLI | ⬜ |
| | 18 | Goal normalizer: model turns free text into fields | agent | ⬜ |
| | 19 | Discover: queries, hard filters, dedupe | agent | ⬜ |
| | 20 | Investigate loop (Abel writes the core) | agent | ⬜ |
| | 21 | Structured extraction with source quotes | agent | ⬜ |
| | 22 | LangGraph wiring: the orchestrator | agent | ⬜ |
| | 23 | Langfuse tracing | observability | ⬜ |
| 4 (22–28 Dec) | 24 | GPA and test-score normalizers | rules | ⬜ |
| | 25 | Eligibility rules in code | rules | ⬜ |
| | 26 | Fuzzy-criterion judge (model) | agent | ⬜ |
| | 27 | Verifier: quote must appear in the source | safety | ⬜ |
| | 28 | MCP input request for missing profile facts | MCP | ⬜ |
| | 29 | Readiness checklist | rules | ⬜ |
| | 30 | Budget caps: stop cleanly at limits | safety | ⬜ |
| | 31 | CLI: init, profile, goal, search, show | CLI | ⬜ |
| | 32 | CLI: track, status | CLI | ⬜ |
| 5 (29 Dec–4 Jan) | 33 | Monitor: hash re-check, change classification | agent | ⬜ |
| | 34 | Monitor: new rounds via Discover | agent | ⬜ |
| | 35 | Package the two Agent Skills | agent | ⬜ |
| | ⛳ | Checkpoint 4 Jan | | |
| 6 (5–11 Jan) | 36 | Ablation switches + hostile-page tests | eval | ⬜ |
| | 37 | Error taxonomy, then fix the largest category | eval | ⬜ |
| 7 (12–18 Jan) | 38 | Web app from the [UI mockup](https://claude.ai/artifact/3DVwT9iN2ge3LUm1Vg5YBG): API layer, then Search, Program, Overview (split into pieces when week 7 starts) | UI | ⬜ |
| stretch | — | Essay brief, calendar export, local model | — | ⬜ |

**Work alongside the code (Abel's, not pieces)**

- [ ] Decision records 0001–0004 (LLM bake-off, Tavily, coverage, sources on every value)
- [ ] Decision record 0005: requirement schema (discriminated union, `any_of`, ISO codes, strictness)
- [ ] Decision record 0006: program schema (`missing` list, document kinds, deadline shape, per-page hashes, funding `none`)
- [ ] Living doc + `product-spec.md` samples: language value → `any_of`; Profile citizenship → `"ID"`;
  Program sample → `tests/fixtures/program_p004.json`; `content_hash` → `pages`
- [ ] Learning notes 01–04: homework + "In my own words" (batched; all written, ready for you)
- [ ] Decision record 0008: profile + goal schema (optional `birth_date`, `lowest_band`, shared vocabulary, AC-10 answers in piece 28)
- [ ] Living doc + `product-spec.md` Profile sample: `"ID"`, `lowest_band`, `birth_date` (= `tests/fixtures/profile_sample.json`)
- [ ] Spike: smolagents vs LangGraph, 12–13 Dec, before piece 22 (decision record)
- [ ] Decision record 0007: web app as a custom frontend (React + FastAPI), local-first, demo mode
- [ ] Living doc: copy the 5 Dec web app changes from `build-plan.md` and `product-spec.md`
  (Web app section, AC-24 to AC-27, goals rule, decision log, open decisions)
- [ ] Label 20 dev programs by 14 Dec
- [ ] Label 30 test programs and freeze the test set by 4 Jan
- [ ] 3 test personas, 5–10 hostile pages
- [ ] Week 8: portfolio write-up; submit 28 Jan

## Decisions made

5 Dec 2026, decision records still to be written:

- LLM: Claude Haiku 5.5 vs DeepSeek Flash, picked by a week-2 bake-off on baseline A. Budget cap $25.
- Search: Tavily, links and snippets only; all page text goes through `fetch_page`.
- Gold set: master's in AI, CS and data; university programs and external scholarships;
  Australia/NZ, Singapore, Hong Kong, Taiwan, China.
- Every extracted value carries a source (the sample Program in `product-spec.md` needs updating).
- Where `servers/` and `eval/` live, and how they import `scout`: decide in week 2.
- Requirement schema: one value model per criterion (discriminated union), time-zone-aware
  datetimes only, unknown fields rejected, language alternatives as `any_of`, ISO 3166 alpha-2 country codes.
- Program schema: explicit `missing` list (requirement / missing / neither → check / unknown / not
  required), documents as kind + count, deadlines as date + optional time + IANA zone (23:59 local
  if no time), one hash per page read (`pages`) instead of one `content_hash`.
- 9 Dec 2026: `Funding.kind` gains `"none"` (the page says there's no funding, with a quote);
  silence stays `missing`. Open for piece 19: does a `full`-funding goal drop programs whose funding is unknown?
- Web app: a custom frontend (React over FastAPI) instead of Gradio, local-first, with a demo mode.
  Designed in the [UI mockup](https://claude.ai/artifact/3DVwT9iN2ge3LUm1Vg5YBG); spec in
  `product-spec.md`, Web app. Goals scope search only; a new goal only when level, funding or start differs.
- 9 Dec 2026: Profile gets an optional `birth_date` (age rules in code; without it, "unknown")
  and `lowest_band` per test. Answers to agent questions (AC-10) are stored from piece 28, not now.

## Built

- Piece 1: `pyproject.toml`, `uv.lock`, `.python-version`, `src/scout/`,
  `tests/test_setup.py`. `uv run pytest` passes and ruff reports no issues.
- Piece 2: `src/scout/schemas.py` (Source, 7 value models, 7 requirement
  classes, `Requirement` union), `tests/test_schemas.py`; pydantic added. 14 passed. Known gaps
  left as homework: `AgeValue` min > max and `NationalityValue(allowed=[])` are accepted.
- Piece 3: `Program` + Funding, Deadline, Document, EssayPrompt, PageSnapshot
  in `schemas.py`; `tests/test_program.py`; fixture `tests/fixtures/program_p004.json`. 26 passed.
  Known gap left as homework: duplicates in `missing` are accepted.
- Piece 4: shared types (`TimeZoneName`, `LanguageTest`, `DocumentKind`);
  Profile, Goal and their parts in `schemas.py`; `tests/test_profile_goal.py`; fixtures
  `profile_sample.json`, `goal_masters_2027.json`. 47 passed.

## What I understand (in my own words)

## Open questions

## Schedule

Started 5 Dec, 4 days after week 1 began; Abel is making up the time.
