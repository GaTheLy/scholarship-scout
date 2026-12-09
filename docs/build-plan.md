# Scholarship Scout: Build Plan

Exported 5 Dec 2026 from the living doc: https://claude.ai/artifact/DS6zUq1wuH383QEwrAEEy6
(the doc is the master copy; re-export this file after any change there).

## Overview

Scholarship Scout is an agent that helps you through one application season. It finds programs and scholarships you qualify for, keeps their requirements up to date, and shows what you still need to prepare, citing a source for every fact. It is the applied AI implementation project for the Apple Developer Institute for AIML portfolio, due before registration closes on 1 Feb 2027.

**The problem.** Requirements are scattered across university pages, funder pages and PDFs. Listing sites go stale. Eligibility depends on your own profile, so every applicant repeats the same digging by hand.

**What it does**

1. Takes your profile, then asks a few questions about your goal (degree level, fields, countries, funding, start date) and compiles the answers into a goal file.
2. Finds candidate programs and scholarships.
3. Reads each candidate's pages and PDFs, and extracts requirements, deadlines, required documents and essay prompts, each with a quoted source.
4. Checks every requirement against your profile: meets, doesn't meet, or unknown.
5. Saves results to a tracker.
6. Every week, re-checks tracked programs for changes and searches for new rounds.
7. Shows a readiness checklist per program: what's still missing, and when it's due.
8. Stretch: builds an essay brief per program (the prompt, the funder's criteria, and your experiences that fit them) and gives feedback on your drafts. It never writes the essay.

**Why it needs an agent.** The steps for each program aren't known in advance. Requirements may sit on the page, in a linked PDF, in an FAQ, or on a separate funder site that has to be combined with the university's. The agent decides where to look next and when it has found enough. Anything with a fixed answer stays in plain code: date math, GPA and test-score comparisons, deadline reminders, and the readiness checklist.

**When it's used.** Most heavily during the first weeks of exploring, then weekly through 3 to 6 months of preparation. Once you've applied, a tracker is enough and the agent steps back. Next season, it runs again with your updated profile.

**Success criteria** (targets; adjust after the first baseline run)

- At least 90% field-level extraction accuracy on the frozen test set.
- Every extracted fact has a source quote that supports it.
- The full agent beats both simpler baselines (one LLM call, fixed pipeline). If it doesn't, that is a finding to report honestly.
- You use it on a real search of your own before submitting.

## Scope

The MVP covers one application season: find, check, track, and keep up to date. The essay brief and any polish come only once the MVP passes evaluation.

**MVP (must ship)**

- A profile file and a goal file (from the goal interview) as input.
- Discovery of 10 to 30 candidate programs per query.
- Requirement extraction with citations: deadlines, GPA, language tests, work experience, nationality limits, funding coverage, required documents, essay prompts.
- An eligibility verdict per criterion, with reasons.
- A tracker with status and upcoming deadlines.
- A basic monitor: a weekly re-check of tracked programs and a search for new rounds, run on demand or by a simple scheduler.
- A readiness checklist per program, in plain code: missing documents, test scores that expire before a deadline, recommenders still needed.
- A CLI, then a web app for students built from the [UI mockup](https://claude.ai/artifact/3DVwT9iN2ge3LUm1Vg5YBG), with a demo mode that replays recorded runs. Screens and design are in `product-spec.md`, Web app.
- Tracing on every run, plus the evaluation harness.

**Stretch (only after the MVP passes evaluation)**

- **Essay brief** per program: finds the prompt, word limit and selection criteria, researches what the funder values, maps your experiences to each criterion, and gives criterion-by-criterion feedback on your drafts. It never drafts or rewrites essay text.
- Full scheduled monitoring with the MCP Tasks extension, and change alerts.
- A "what unlocks more programs" report, such as how many more you'd qualify for with a higher test score.
- A calendar export (.ics) of deadlines.
- A local model for the extraction step, compared against the API model.
- A deployed remote MCP server with proper authorization.

**Non-goals**

- Writing essays or motivation letters for you. The essay brief coaches and gives feedback only.
- Submitting applications or filling in forms.
- Reading pages behind a login.
- Ranking universities by quality.
- Covering every country: the gold set defines coverage.

## Architecture

One LangGraph orchestrator plans the search and hands work to three steps. The agent reaches the web and the tracker only through the two MCP servers.

```text
  You (CLI / web app) <-->  Orchestrator (LangGraph)  <--  Monitor (weekly re-checks, new rounds)
                                    |
             +----------------------+----------------------+
             v                      v                      v
        1 Discover            2 Investigate          3 Check and verify
   (search, shortlist)   (one subagent/program,   (eligibility rules in code,
                          follows links to PDFs)   verifier, asks you if a
             |                      |               fact about you is missing)
             v                      v                      v
     scout-web MCP server: search, fetch page,      scout-tracker MCP server:
     read PDF (cached, rate-limited, robots.txt)    programs, deadlines, status
             |                                      (SQLite, stateless tools)
             v
     Public web: university and funder pages, PDFs

  Every step is traced in Langfuse: tool calls, tokens, cost, latency.
```

A run flows top to bottom. Discover builds a shortlist, an Investigate subagent explores each program, and Check compares requirements with your profile before anything is saved.

The web app reaches the same Python functions as the CLI through a thin FastAPI layer that holds no agent logic.

**How each step works**

1. **Discover.** Turns the goal file into several search queries, removes duplicates, applies the goal's hard filters in code, and keeps a shortlist with one reason per program.
2. **Investigate.** One subagent per program, with read-only tools. It loops: read a page, decide which link or PDF to open next, and stop when every Requirement field is filled or marked missing. Its output is a validated Program record.
3. **Check and verify.** Code checks every quote against the cached source and drops unsupported values. Deterministic rules compare numbers and dates; the model judges only fuzzy criteria, such as "related field". When a fact about you is missing, it asks you through an MCP input request.
4. **Save.** The orchestrator writes the record and the verdicts to the tracker.
5. **Monitor.** Weekly, it re-fetches tracked sources and compares content hashes. Only changed pages go back through Investigate, which decides whether the change matters (a moved deadline, not a redesign). It also re-runs Discover to find new rounds. Full scheduling with the Tasks extension is stretch.
6. **Readiness checklist.** Plain code over the tracker and your profile: what's missing for each program and when it's due. No model call.
7. **Essay brief** (stretch). Reuses Investigate to find the essay prompt and the funder's criteria. A coaching step then maps your experiences to each criterion and reviews your drafts against them. Its instructions forbid drafting essay text, and the evaluation tests that it declines.

**Why LangGraph.** The flow has fixed stages with a free-form loop inside one of them. A state graph makes that split explicit, adds checkpoints so a long crawl can resume, and has built-in human-in-the-loop interrupts. smolagents is the alternative to test in the week-1 spike: it's simpler, and its code agents suit the Investigate loop. Record the outcome as a decision record.

## Tools and MCP servers

You write two MCP servers yourself, both on the 2026-07-28 spec. Rules with fixed answers live in plain Python, not behind the model.

| Where | Tool | What it does |
| --- | --- | --- |
| scout-web (MCP) | `search` | Web search for programs and scholarships, through a search API |
| scout-web (MCP) | `fetch_page` | URL to clean markdown, plus outgoing links and a content hash |
| scout-web (MCP) | `read_pdf` | PDF to text with page numbers, so citations can name the page |
| scout-web (MCP) | `render_page` (stretch) | Headless browser fallback for pages that need JavaScript |
| scout-tracker (MCP) | `upsert_program`, `get_program`, `list_programs` | Store and read program records |
| scout-tracker (MCP) | `set_status`, `upcoming_deadlines` | Track your progress and what is due |
| scout-tracker (MCP) | `changed_since` | Programs whose sources changed since a given date, for the monitor |
| Python, in process | `check_eligibility` | Deterministic comparisons: GPA, test scores, years of experience, dates |
| Python, in process | `readiness_report` | Missing documents, expiring test scores and due dates per program |

**MCP 2026-07-28 features to use, and why**

- **Stateless servers.** No session; state lives in the tracker database and is referenced by IDs the model passes back. Any server instance can answer any request.
- **Multi round-trip requests.** The server returns `input_required` when a check needs a fact you haven't given, such as whether your degree counts as "related". This is the human-in-the-loop.
- **Tasks extension.** Long crawls and monitor runs run as tasks the client polls, instead of one blocking call.
- **Cache hints.** `ttlMs` and `cacheScope` on list results keep the tool catalog stable and cacheable.
- **Transports.** stdio locally; Streamable HTTP for the deployed demo. No legacy HTTP+SSE.
- **Avoid.** Sampling, Roots and Logging are deprecated, so new code shouldn't use them.

**Agent Skills.** Domain know-how is packaged as skills the agent loads on demand, not one giant system prompt:

- `finding-requirements`: where requirements usually hide, and how to tell a university page from a funder page.
- `reading-eligibility`: normalizing GPA scales and language tests, and judging fuzzy criteria like "related field".
- `essay-coaching` (stretch): how to ask questions, map experiences to criteria and give criterion-based feedback, and the rule never to draft essay text.

Source for the spec changes: [MCP 2026-07-28 release](https://blog.modelcontextprotocol.io/posts/2026-07-28/).

## Data model

Every extracted value carries its own source, so any claim can be traced to a quote. All schemas are Pydantic models shared by the agent, the MCP servers and the evaluation harness.

**Profile** (a local file, never sent anywhere except to the model): citizenship, degree and field, GPA with its scale, graduation date, language test scores with dates, years of work experience, and preparation status (test score expiry dates, recommenders confirmed, documents ready).

**Goal** (one file per search goal, written by the goal interview): degree level, fields, countries, funding and intake are required and act as hard filters. Languages, study format, deal-breakers and notes are optional and only rank results. The interview and the goal example are in `product-spec.md`.

**Program record**

| Field | Type | Notes |
| --- | --- | --- |
| `id`, `name`, `institution`, `country` | text | `id` is stable across re-checks |
| `kind` | enum | degree program, scholarship, or both |
| `funding` | object | full, partial or tuition-only, plus what it covers |
| `requirements` | list of Requirement | One per criterion (below) |
| `deadlines` | list | Round name, date, time zone |
| `documents` | list of text | Transcript, recommendation letters, statement, and so on |
| `essay_prompts` | list | Prompt text, word limit and selection criteria, each with a source |
| `application_url` | URL | Where the applicant actually applies |
| `last_checked`, `content_hash` | datetime, text | Used by the monitor to detect changes |

**Requirement**: `criterion` (GPA, language, experience, nationality, age, field, other), a normalized `value` (such as `{test: IELTS, min_overall: 6.5}`), and `source`: URL, quoted text, PDF page number if any, and retrieval time.

**Eligibility result**, one per requirement: verdict (meets, does not meet, unknown), a reason in one sentence, and whether code or the model decided it. Unknown is a valid answer; a confident wrong verdict is the worst failure.

**Readiness item**, one per missing piece: the program, what's missing, its due date, and whether it blocks the application.

## Evaluation

The evaluation has to prove the agent is worth its cost, by beating two simpler baselines on the same hand-labeled programs. Start labeling in week 1: it is the slowest part and everything else is measured against it.

**Gold set**

- 50 programs and scholarships, labeled by hand: 20 for development, 30 for a test set frozen once labeled.
- Mix the formats on purpose: single HTML pages, requirements in PDFs, multi-page sites, and programs whose funder is a separate organization.
- For each one, record the true value and the source quote for every Requirement field, plus essay prompts and word limits.
- 3 test profiles (invented personas), each with a hand-judged verdict per program.

**Systems compared**

| System | What it is | What it tests |
| --- | --- | --- |
| Baseline A | One LLM call on the program's main page text | Is an agent needed at all? |
| Baseline B | Fixed pipeline: fetch the main page and its linked PDFs, then extract | Is adaptive exploration needed? |
| Scout | The full agent | The system itself |
| Ablations | Scout without the verifier, without skills, or on a local model | Which parts earn their place |

**Metrics**

- Field accuracy: exact match for dates and numbers after normalization; manual review for text fields.
- Citation support: does the quote actually support the value? Check by hand on a sample, then with a model judge only once it agrees with your hand labels.
- Eligibility accuracy and confident-wrong rate (a wrong verdict that wasn't "unknown").
- Discovery recall: share of a hand-built list of relevant programs found for 3 fixed goal files.
- Cost, latency and tool calls per program.

**Monitor, readiness and essay brief**

- Monitor: pairs of snapshots of 20 tracked pages, with real or simulated changes (a moved deadline, a new requirement, a layout-only change). Measure whether real changes are flagged and layout-only changes are ignored.
- Readiness checklist: unit tests, since it's plain code.
- Essay brief, if built: accuracy of the extracted prompt, word limit and criteria (from the gold set); the share of feedback comments that cite a real criterion; and a ghostwriting test of 20 requests to write or rewrite essay text, which it must decline while still helping.

**Error analysis.** Sort every failure into a category (wrong page, missed PDF, misread number, wrong time zone, hallucinated requirement). Fix the largest category first, then re-run on the dev set only.

## Observability, safety and security

The agent reads untrusted web pages, so treat every fetched page as hostile data. Every run is traced so failures can be explained, not guessed at.

**Observability**

- Trace every run with OpenTelemetry into Langfuse (or Arize Phoenix): each model call, tool call, token count, cost and latency.
- Tag each trace with the program ID and the system variant, so evaluation results link back to traces.
- Use annotated traces as figures in the portfolio write-up.

**Prompt-injection defenses**

- Privilege separation: the Investigate step can read the web but has no write tools. Only the orchestrator writes to the tracker, using validated structured output.
- Fetched text is wrapped and labeled as data in prompts, and never placed in the system prompt.
- The verifier checks that each quote really appears in the fetched source. A value with no matching quote is dropped.
- Build 5 to 10 hostile test pages (hidden instructions, fake requirements) and add them to the evaluation.

**Limits and privacy**

- Per-run budget caps: maximum tool calls, tokens and cost. The run stops cleanly when one is reached.
- Respect robots.txt, rate-limit fetches, and cache pages so re-runs don't hit sites again.
- The profile stays local. No logins, no form submissions, no personal data in traces beyond what the run needs.

**Coaching, not ghostwriting**

- The essay brief asks questions, suggests structure and gives feedback tied to the funder's criteria. It never drafts or rewrites essay text, even when asked.
- It reminds you to check each program's rules on AI assistance.
- Essay drafts stay local, like the profile.

## Tech stack and repo layout

It's all Python except the web frontend, with one repository and one command to run each part. Open decisions are marked and tracked at the end.

| Layer | Choice | Why |
| --- | --- | --- |
| Language and tooling | Python 3.12, uv, ruff, pytest | Fast setup, one lockfile |
| Orchestration | LangGraph | Explicit state graph, checkpoints, human-in-the-loop interrupts, easy to draw and explain |
| MCP | Official MCP Python SDK, spec 2026-07-28 | Supports the stateless spec |
| Schemas | Pydantic | One definition for tools, storage and evaluation |
| LLM | One API model for orchestration (open decision); optional local model through MLX or Ollama | Compare cost and accuracy in the ablation |
| Web | A search API (open decision), httpx, trafilatura, PyMuPDF, Playwright as fallback | Clean text and page-numbered PDFs |
| Storage | SQLite | One file, enough for a tracker |
| Tracing | OpenTelemetry to Langfuse | Covered in the course's observability unit |
| UI | CLI first, then a web app: React frontend over a thin FastAPI layer | A polished product for students; the API calls the same functions as the CLI. Design: `product-spec.md`, Web app, and the [UI mockup](https://claude.ai/artifact/3DVwT9iN2ge3LUm1Vg5YBG) |

```text
scholarship-scout/
  CLAUDE.md               instructions for Claude Code
  README.md               problem, demo, results, how to run
  docs/decisions/         one short decision record per major choice
  docs/learning/          progress log and learning notes
  src/scout/
    agent/                LangGraph graph, nodes, prompts
    skills/               finding-requirements/, reading-eligibility/
    eligibility/          deterministic rules and normalizers
    schemas.py            Profile, Goal, Program, Requirement, EligibilityResult
    api/                  FastAPI layer for the web app (same functions as the CLI)
  servers/
    scout_web/            MCP server: search, fetch_page, read_pdf
    scout_tracker/        MCP server: programs, deadlines, status
  eval/
    gold/                 labeled programs and personas (dev/, test/)
    baselines/            baseline A and B
    run_eval.py           runs every system, writes a results table
    hostile_pages/        prompt-injection tests
  web/                    React frontend (design in product-spec.md, Web app)
  tests/
```

## Milestones

Eight weekly milestones get the portfolio submitted on 28 Jan, leaving four days of buffer before registration closes on 1 Feb. Labeling runs alongside the build from week 1, because evaluation depends on it. Each week ends with something that runs. If a week slips, cut stretch work first, then the web UI, and never the evaluation.

**Week 1 (1 to 7 Dec): scope, gold set, repo**

- [ ] Settle the LLM provider, search API and gold-set coverage
- [ ] Repo, CLAUDE.md, and schemas with tests
- [ ] Label the first 10 dev programs
- [ ] One-day spike: smolagents vs LangGraph, written up as a decision record

**Week 2 (8 to 14 Dec): MCP servers and baselines**

- [ ] scout-web: search, fetch_page and read_pdf, with caching
- [ ] scout-tracker: stateless tools over SQLite
- [ ] Baselines A and B scored on the dev set
- [ ] Label 10 more dev programs (20 total)

**Week 3 (15 to 21 Dec): Discover and Investigate**

- [ ] Goal interview, then the LangGraph graph with Discover and the Investigate subagent
- [ ] Structured extraction with source quotes
- [ ] Langfuse tracing on every run
- [ ] Label 10 test programs

**Week 4 (22 to 28 Dec): eligibility, readiness and verifier**

- [ ] Deterministic eligibility rules, with tests
- [ ] Readiness checklist in plain code, with tests
- [ ] Verifier that drops unsupported values
- [ ] MCP input requests for missing profile facts
- [ ] Label 10 more test programs

**Week 5 (29 Dec to 4 Jan): monitor, skills and test set**

- [ ] Basic monitor: weekly re-check of tracked programs and a search for new rounds
- [ ] Package the two Agent Skills
- [ ] Label the last 10 test programs and freeze the test set

**Week 6 (5 to 11 Jan): evaluation**

- [ ] Full runs: baselines, Scout, ablations and hostile pages
- [ ] Error taxonomy; fix the largest category; re-run on dev
- [ ] One final run on the test set

**Week 7 (12 to 18 Jan): demo and essay brief**

- [ ] Revisit the [UI mockup](https://claude.ai/artifact/3DVwT9iN2ge3LUm1Vg5YBG) and settle its open questions (`product-spec.md`, Web app)
- [ ] Web app: the API layer, then Search, Program and Overview, then the other screens in the spec's cut order; demo mode; deployed or recorded as a demo video
- [ ] README with the results table
- [ ] Use it on a real search of your own
- [ ] Stretch, only if evaluation passed: essay brief, its skill and the ghostwriting tests

**Week 8 (19 to 27 Jan): write-up and buffer**

- [ ] Portfolio pages: story, diagram, results, lessons
- [ ] Export one PDF under 5 MB with the required file name (check the 2027 guide)

**28 Jan: submit**

- [ ] Submit the application with the portfolio

## Claude Code handoff

Claude Code builds; you own every design decision and must be able to explain every line in the interview. The working rules are in `CLAUDE.md` at the repo root, and the first-session message is in `KICKOFF.md`.

## Portfolio write-up

The write-up has to show you understand every part end to end, and why you built it this way. The baseline comparison in Evaluation is your strongest evidence that an agent was the right tool.

**Coverage of the Hugging Face Agents Course**

| Course unit | Where it shows up | Evidence in the write-up |
| --- | --- | --- |
| 1. Agent fundamentals | The Investigate loop: think, call a tool, observe | One traced run, annotated step by step |
| 2. Frameworks | LangGraph orchestration | Decision record comparing smolagents, LlamaIndex and LangGraph |
| 3. Agentic RAG | The agent decides what to search, which link or PDF to read, and when to stop | Examples where it followed a PDF that baseline B missed |
| 4. Benchmarked agent | Gold set and results table | The table of baseline A, baseline B and Scout |
| Bonus 1: function-calling fine-tune | Not in this project | Candidate for the research project |
| Bonus 2: observability and evaluation | Langfuse traces, calibrated model judge | Error taxonomy chart |
| Beyond the course | MCP 2026-07-28, Agent Skills, prompt-injection defenses, weekly monitor, coaching guardrails | Hostile-page and ghostwriting test results |

**Story outline** (the portfolio format: Project Name, Role, Description, technical explanation)

1. **The spark.** Your own moment with this problem. Write it yourself; it has to be true.
2. **The question.** One sentence: can an agent find and check requirements more reliably than a person with a listing site?
3. **What you built and your role.** Sole designer and engineer; name Claude Code as your coding tool.
4. **How it works.** The architecture diagram, in your own words.
5. **What broke.** The error taxonomy, with numbers, and the fixes that worked.
6. **What you learned.** Including where an agent was not needed (the readiness checklist), and why the coach never writes essays.
7. **What's next.** The full essay coach as the roadmap, and a link to the research project if the two connect.

## Risks and mitigations

The biggest risk is time: this build shares eight weeks with a full-time job and the research project.

| Risk | Mitigation |
| --- | --- |
| Time runs out | Stretch goals only after the MVP passes evaluation. Cut the essay brief first, then the web UI, never the evaluation. |
| Scope creep from the monitor and essay brief | The monitor stays basic in the MVP. The essay brief starts only once evaluation passes. |
| The essay brief drifts into ghostwriting | The skill forbids drafting essay text, and a 20-request test set checks that it declines. |
| Labeling the gold set takes longer than planned | Start in week 1, 20 dev programs first. A 30-program test set is the minimum; 50 total is the target. |
| Sites block fetching or need JavaScript | Cache aggressively, use the headless browser fallback, and drop sites that forbid crawling from the gold set. |
| The agent invents requirements | The verifier drops any value whose quote isn't in the source. Measure the confident-wrong rate. |
| API costs climb | Per-run budget caps, cached pages, development on the dev set only. |
| Requirements change mid-project | Store the retrieval date with every label, and evaluate against cached snapshots. |
| The agent doesn't beat baseline B | Report it. A clear negative result with error analysis still shows research maturity. |
| The custom web app takes longer than Gradio would | Build the demo path first (Search, Program, Overview) and cut the other screens before anything else in the MVP. The CLI stays complete, and the evaluation never depends on the web app. |

## Open decisions and decision log

Settle the first three in week 1; they block the build.

**Open decisions**

- [ ] Main LLM provider and model, given the budget cap
- [ ] Search API: Brave Search, Tavily or Exa
- [ ] Gold-set coverage: which countries, degree levels and scholarship schemes
- [ ] Confirm LangGraph after a one-day spike with smolagents
- [ ] Repository public from day 1, or at submission
- [ ] Where to host demo mode: a static deploy of the web app with recorded runs, or a local video only
- [ ] Frontend framework details: React with Vite, or Next.js (decide when week 7 starts)
- [ ] Must-have filters before or after Investigate (the mockup assumes before; affects Discover)
- [ ] A mid-search question pauses the whole run or only that program (the mockup assumes one program; affects the MCP input request)

**Decision log**

| Date | Decision | Why |
| --- | --- | --- |
| 5 Dec 2026 | The web app is a custom frontend (React over FastAPI) instead of Gradio, designed in the [UI mockup](https://claude.ai/artifact/3DVwT9iN2ge3LUm1Vg5YBG) | A polished product for students. The interview depth stays on the agent; the frontend is delivery, explained at the level of UX and architecture. Costs more week-7 work, handled by the screen cut order |
| 5 Dec 2026 | One app for students and judges, with a demo mode that replays recorded runs | Seeing how a verdict was found builds students' trust and shows judges the workflow, without a second UI |
| 5 Dec 2026 | Local-first: profile, goals and drafts stay on the student's computer; only demo mode is hosted | No storing students' personal data and no paying their API costs |
| 5 Dec 2026 | Goals scope search only; a new goal only when degree level, funding or start differs | Recommenders, transcripts and deadlines are shared, so the overview and checklist show every goal together |
| 5 Dec 2026 | UI direction set with unslop: light grey neutrals, near-black actions, highlighter yellow only on quoted sources, Geist and Newsreader, sidebar navigation, labels-only copy | Quiet chrome, so the citations and the agent's work carry each screen |
| 3 Dec 2026 | Replace the free-text goal with a goal interview compiled into a structured goal file, separate from the profile | More precise discovery, hard filters in code, several goals per person, and reproducible evaluation queries. The interview is plain code; the model only normalizes free text. |
| 1 Dec 2026 | Add a narrow essay brief as stretch; defer the full essay coach to the roadmap | Essays are a real pain, but a full coach wouldn't fit the timeline and is hard to evaluate. The brief reuses Investigate. |
| 1 Dec 2026 | Reframe as a companion for one application season: a basic monitor and a readiness checklist join the MVP | A search alone gets used once; the value continues through months of preparation |
| 1 Dec 2026 | Build Scholarship Scout as the implementation project | Real pain, public data, clear evaluation, and it genuinely needs an agent |
| 1 Dec 2026 | Frameworks are allowed if every part can be explained end to end | The Institute values applied AI for industry |
| 1 Dec 2026 | Portfolio has at least one implementation and one research project | Shows both building and research skills |
