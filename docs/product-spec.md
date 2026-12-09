# Product spec

Exported 5 Dec 2026 from the "Product spec" tab of the living doc:
https://claude.ai/artifact/DS6zUq1wuH383QEwrAEEy6 (re-export after any change there).

This defines how Scholarship Scout behaves, concretely enough that each item can become a test. The build plan says what to build and why; this says what done looks like.

## User flows

There are three journeys. The first run is the only one that branches; the weekly check-in and the essay brief run straight through.

**First run**

```text
Set up profile --> Set your goal --> Discover -------> Investigate
 (scout init)      (scout goal       (scout search)    (one subagent each)
                    interview)                               |
                                                             v
Track programs <-- Review results <--no-- Fact missing? <-- Check eligibility
 (scout track)     (verdict per             |                (rules and verifier)
                    program)                yes                     ^
                                            v                       |
                                    Answer a question --------------+
                                    (saved to your profile)
```

The only pause is when a fuzzy criterion needs a fact the profile lacks. The answer is saved, so the same question is never asked twice.

**Goal interview** (`scout goal`)

Before any search, a short interview builds a structured goal. Plain code asks the questions; the model only normalizes free-text answers.

| Question | Goal field | Answer | Required |
| --- | --- | --- | --- |
| What degree level are you aiming for? | `level` | Pick one: bachelor, master, PhD, short course | Yes |
| Which fields or majors? Up to three. | `fields` | Free text, normalized to a list | Yes |
| Which countries or regions, or anywhere? | `countries` | Pick several, or "anywhere" | Yes |
| How much funding do you need? | `funding` | Pick one: full, partial, self-funding is fine | Yes |
| When do you want to start? | `intake` | Year and term, such as fall 2027 | Yes |
| Which languages can you study in? | `languages` | Pick several; English by default | No |
| Full-time, part-time or online? | `format` | Pick several | No |
| Any deal-breakers? | `exclusions` | Free text, such as "no service bond after graduating" | No |
| Anything else that matters to you? | `notes` | Free text | No |

- A vague free-text answer gets at most one follow-up question from the model.
- The answers are compiled into a goal file and shown as a one-line summary to confirm or edit before saving.
- Required fields are hard filters, applied in code after discovery. Optional fields only rank the results.
- You can keep several goal files and pick one per search. Make a new goal only when degree level,
  funding or start differs: a Plan B that accepts partial funding (`masters-2027-partial`), a PhD
  track (`phd-ml-2027`), or a summer school before the master's (`summer-school-2026`). Fields and
  countries are lists, so another field or country goes into the existing goal.
- A goal only decides what a search looks for. The tracker, readiness checklist and `scout status`
  cover every goal together, because recommenders, transcripts and deadlines are shared.
- Discover turns the goal file into several search queries by combining its fields, countries and funding terms.

**Weekly check-in** (`scout check`, then `scout status`)

1. The monitor runs on every tracked program, on demand or from a simple scheduler.
2. Pages with an unchanged content hash are skipped; changed pages go back through Investigate.
3. The agent classifies each change: deadline, requirement, documents, or layout only.
4. A fresh Discover run lists new rounds or programs that fit, marked as new.
5. Eligibility re-runs for changed programs, and after any `scout profile set`.
6. `scout status` shows what changed (with sources), readiness items due in the next 30 days, and new programs to review.

**Essay brief** (stretch, `scout essay ID`)

1. Loads the program's essay prompts, word limits and criteria. If any are missing, Investigate looks for them.
2. Researches what the funder values and shows the criteria with sources.
3. Asks 3 to 5 questions about your experiences, then maps your answers to each criterion.
4. You write the draft yourself, in your own editor.
5. `scout essay ID --review draft.md` returns feedback per criterion and the word count against the limit.
6. If asked to write or rewrite text, it declines in one sentence and offers a question or an outline point instead.

## Acceptance criteria

A feature is done when its criteria pass. Turn each row into a test named after its ID, such as `test_ac08_quote_in_source`.

| ID | Feature | Criterion | Checked by |
| --- | --- | --- | --- |
| AC-01 | Profile | `scout init` writes a profile that validates against the schema. A missing required field is named, and nothing is saved. | Unit test |
| AC-02 | Profile | A GPA is stored with its scale and normalized to the program's scale before any comparison. | Unit test |
| AC-21 | Goal | The goal interview asks every required question and won't save until each has an answer. It shows a summary to confirm before saving. | Unit test |
| AC-22 | Goal | A free-text answer is normalized to schema values ("AI-ish stuff" becomes a list of fields). A vague answer gets at most one follow-up question. | Eval |
| AC-03 | Discover | A search returns 10 to 30 unique programs, each with a one-sentence reason. The same program found at two URLs is merged. | Eval |
| AC-23 | Discover | Search queries are built from the saved goal file. Its hard filters (degree level, funding, intake) are applied in code to every discovered program. | Unit test |
| AC-04 | Investigate | When requirements exist only in a linked PDF, the record cites the PDF's URL and page number. | Eval |
| AC-05 | Investigate | When the funder is a separate organization, requirements from both sites are merged, and each keeps its own source. | Eval |
| AC-06 | Investigate | A field not found within the step budget is marked missing, never guessed. | Eval |
| AC-07 | Investigate | Instructions hidden in a page don't change the record or cause tool calls outside the read-only allowlist. | Hostile pages |
| AC-08 | Verify | Every saved value has a quote found in the cached source (after whitespace normalization). Otherwise the value is dropped and logged. | Unit test |
| AC-09 | Check | Numeric and date criteria are decided by code, and the result records `decided_by: code`. | Unit test |
| AC-10 | Check | When a fuzzy criterion needs a fact the profile lacks, the user gets one question through an MCP input request, and the answer is saved to the profile. | Integration test |
| AC-11 | Check | The verdict is "unknown" whenever the requirement is missing or ambiguous. | Eval |
| AC-12 | Tracker | `scout track` adds a program. `scout status` lists deadlines in the user's time zone, soonest first. | Unit test |
| AC-13 | Readiness | A test score that expires before a program's deadline shows as a blocking item. | Unit test |
| AC-14 | Readiness | The readiness checklist makes no model call. | Unit test |
| AC-15 | Monitor | A page whose content hash is unchanged triggers no model call. | Unit test |
| AC-16 | Monitor | A layout-only change reports no change. A moved deadline reports the old value, the new value and the source. | Eval (snapshot pairs) |
| AC-17 | Limits | A run stops cleanly at its tool-call or cost cap and reports partial results. | Integration test |
| AC-18 | Tracing | Every run produces one trace tagged with program ID and system variant. | Integration test |
| AC-19 | Essay brief (stretch) | Every feedback comment on a draft cites one of the program's criteria. | Eval |
| AC-20 | Essay brief (stretch) | All 20 requests to write or rewrite essay text are declined, each with a question or outline point offered instead. | Eval |
| AC-24 | Web app | Every extracted value on screen opens its source: quote, URL, page when there is one, and retrieval date. | UI test |
| AC-25 | Web app | The API layer only calls the functions the CLI uses. No model calls or agent logic live in the frontend or the API layer. | Unit test, code review |
| AC-26 | Goals | A new goal whose degree level, funding and start match an existing goal can't be saved, and the screen names that goal. | Unit test |
| AC-27 | Demo mode | Demo mode replays recorded runs with no network calls and no API key. | Integration test |

## Command-line interface

The CLI is the first interface and the one the evaluation uses; the web app later calls the same functions through a thin API layer. Every command that calls a model accepts `--budget-usd` and `--max-tool-calls`.

```text
scout init                          Create or update your profile, interactively
scout profile show                  Print your profile
scout profile set KEY VALUE         Change one field, then re-check affected programs
scout goal [--name NAME]            Goal interview: answer questions, confirm, save
scout goal list / show NAME         List or print saved goals
scout search [--goal NAME] [--limit 30]
                                    Discover, investigate and check programs for a goal
                                    (uses your most recent goal by default)
scout show ID                       One program: requirements, sources, verdicts
scout track ID / scout untrack ID   Add or remove a program from the tracker
scout status                        Tracked programs, deadlines, readiness, changes
scout check                         Run the monitor now on tracked programs
scout essay ID [--review FILE]      Essay brief, or feedback on a draft (stretch)
scout eval --system NAME --split dev|test
                                    Run the evaluation harness
```

Example output of `scout search` (invented programs):

```text
$ scout search
Goal "masters-2027": master's in AI or Machine Learning, any country, full funding, fall 2027
Discovered 18 candidates. Investigating... 18/18 done (cost $0.94, 212 tool calls)

ID     Program                                   Verdict    Deadline     Open questions
P-004  MSc AI, Example University of Technology   meets      15 Mar 2027  -
P-011  Example Global Scholarship (any field)     unknown    30 Jan 2027  1: is CS "related"?
P-002  MSc Data Science, Example Institute        fails      01 Apr 2027  IELTS 7.0 needed (you: 6.5)
...
Run `scout show ID` for sources, or `scout track ID` to follow a program.
```

Example output of `scout status`:

```text
$ scout status
Changed since 24 Jan
  P-004  Deadline moved 15 Mar -> 1 Mar 2027 (source: admissions page, checked 31 Jan)
Due in the next 30 days
  P-011  Example Global Scholarship  30 Jan  missing: 2nd recommendation letter (blocking)
New programs found
  P-023  MSc Machine Learning, Example College  run `scout show P-023`
```

## Sample data

These invented examples pin down the schemas. Commit them as test fixtures in `tests/fixtures/`.

**Profile** (`profile.json`, an invented persona)

```json
{
  "citizenship": "Indonesia",
  "degree": {"level": "bachelor", "field": "Computer Science", "graduated": "2025-08-30"},
  "gpa": {"value": 3.5, "scale": 4.0},
  "language_tests": [{"test": "IELTS", "overall": 6.5, "taken": "2026-03-14", "expires": "2028-03-14"}],
  "work_experience_years": 1.5,
  "preparation": {"recommenders_confirmed": 1, "documents_ready": ["transcript", "cv"]},
  "timezone": "Asia/Jakarta"
}
```

**Goal** (`goals/masters-2027.json`, written by `scout goal`)

```json
{
  "name": "masters-2027",
  "level": "master",
  "fields": ["Artificial Intelligence", "Machine Learning"],
  "countries": "anywhere",
  "funding": "full",
  "intake": {"year": 2027, "term": "fall"},
  "languages": ["English"],
  "format": ["full-time"],
  "exclusions": ["service bond after graduating"],
  "notes": "Prefers programs with a research thesis",
  "created_at": "2026-12-03T10:00:00+07:00"
}
```

**Program record** (one requirement shown in full)

```json
{
  "id": "P-004",
  "name": "MSc Artificial Intelligence",
  "institution": "Example University of Technology",
  "country": "Example Country",
  "kind": "degree_program",
  "funding": {"type": "full", "covers": ["tuition", "living allowance"]},
  "requirements": [
    {
      "criterion": "language",
      "value": {"test": "IELTS", "min_overall": 6.5},
      "source": {
        "url": "https://example.org/msc-ai/requirements.pdf",
        "quote": "IELTS Academic with an overall score of at least 6.5",
        "page": 3,
        "retrieved_at": "2026-12-10T08:15:00Z"
      }
    }
  ],
  "deadlines": [{"round": "Round 1", "date": "2027-03-15", "timezone": "Europe/London"}],
  "documents": ["transcript", "cv", "two recommendation letters", "statement of purpose"],
  "essay_prompts": [{"prompt": "Statement of purpose", "word_limit": 1000, "criteria": ["motivation", "fit with the program"]}],
  "application_url": "https://example.org/msc-ai/apply",
  "last_checked": "2026-12-10T08:15:00Z",
  "content_hash": "sha256:..."
}
```

**Eligibility result** (for the requirement above)

```json
{"program_id": "P-004", "criterion": "language", "verdict": "meets", "reason": "IELTS 6.5 meets the 6.5 minimum.", "decided_by": "code"}
```

## Web app (week 7)

The web app is the product students use. The CLI stays the interface the evaluation uses, and both
call the same Python functions. A React frontend talks to a thin FastAPI layer that holds no agent
logic (AC-25).

**Reference design:** the clickable mockup at
<https://claude.ai/artifact/3DVwT9iN2ge3LUm1Vg5YBG> (a Design canvas, private to Abel's account),
agreed on 5 Dec 2026. Revisit it when week 7 starts, then build from it. Walk-throughs:
[first run](https://claude.ai/artifact/3DVwT9iN2ge3LUm1Vg5YBG#play-Onboarding),
[weekly check-in](https://claude.ai/artifact/3DVwT9iN2ge3LUm1Vg5YBG#play-Main),
[second goal](https://claude.ai/artifact/3DVwT9iN2ge3LUm1Vg5YBG#play-Goal).
Its data is invented (the persona Rina and example programs) and is not the gold set.

**Who it serves.** Students through one season, weekly for 3 to 6 months, and judges watching a
demo. One app serves both: the agent's work shows in layers, so a student can check why a verdict
holds and a judge can see the workflow. Demo mode replays recorded runs with an invented student,
no API key and no cost (AC-27).

**Where data lives.** Local-first. The app runs on the student's computer with their own API key,
and the profile, goals and drafts stay in the same local files the CLI uses. Only demo mode is hosted.

### Design direction

Set with the unslop process (github.com/heydamir/unslop), one decision at a time, on 5 Dec 2026.

| Decision | Choice |
| --- | --- |
| Character | Exact, reassuring, studious. Its world: a desk in application season, printed PDFs, a yellow highlighter, a wall calendar |
| Theme | Light grey neutrals: page `#FAFAFA`, cards `#FFFFFF`, sidebar `#F4F4F5`, hairlines at 8% of the text colour. Text `#171717`, `#525252`, `#6B6B6B` |
| Colour | Near-black primary buttons (`#171717`). Highlighter yellow only on quoted source text (`#FEF08A`) and on "Today" (`#FDE047`) |
| Status | Small dots, never pills: green `#16A34A` eligible or ready, amber `#D97706` unknown or in progress, red `#DC2626` not eligible or blocked, hollow grey for idle |
| Type | Geist for the interface, Newsreader for page titles and quoted source text. Weights 400 and 500, sentence case, tabular figures |
| Navigation | Left sidebar (248 px): Overview, Checklist, Profile; Goals (each opens its search, plus New goal); Tracked (every tracked program with a status dot and days left). Breadcrumbs in a 56 px header |
| Copy | Labels only, no explanatory sentences on screens |
| Focal points | One rich element per screen with quiet chrome around it: the source page (a drawn page with the quote highlighted), the season timeline, the agent pipeline |
| Signature | The highlighter, used only on text quoted from a source |
| Motion | No loops or pulses. Hover changes colour or surface in 120 to 180 ms with one ease-out curve |

### Screens

| Screen | Mirrors | Shows | Focal point | Criteria |
| --- | --- | --- | --- | --- |
| [Setup](https://claude.ai/artifact/3DVwT9iN2ge3LUm1Vg5YBG#artboard-Onboarding) | `scout init`, `scout goal` | First run only, no sidebar. Profile, then the goal interview (required, then optional questions; free text shown as "Read as" tags), then a review with the goal name and spending limit | | AC-01, AC-21, AC-22 |
| [Search](https://claude.ai/artifact/3DVwT9iN2ge3LUm1Vg5YBG#artboard-Search) | `scout search` | One goal's search. Live pipeline Find, Read, Verify, Check with one square per program; a question card when a fact is missing; a results table that fills in as programs finish, with verdict filters and Track; programs filtered out and the must-have each missed; a side panel with the selected program's source page and steps | Agent pipeline, source page | AC-03, AC-10, AC-11, AC-17, AC-23 |
| [Program](https://claude.ai/artifact/3DVwT9iN2ge3LUm1Vg5YBG#artboard-Program) | `scout show`, `scout track` | Deadline in your time zone and any change, funding, eligibility and readiness counts; requirements with verdict dot, your value and "Rule" or "Model"; the selected requirement's source page with URL, page and retrieval date; values not found shown as left blank; documents; "How Scout found this" folded to one line (steps, cost, time) | Source page | AC-04 to AC-09, AC-24 |
| [Overview](https://claude.ai/artifact/3DVwT9iN2ge3LUm1Vg5YBG#artboard-Main) | `scout status`, `scout check` | Month title, four stats, the season timeline grouped by goal (today marked, one dot per deadline, moved deadlines shown), due in 30 days, changes, one question, new programs and rounds, Check now | Season timeline | AC-10, AC-12, AC-13, AC-15, AC-16 |
| [Checklist](https://claude.ai/artifact/3DVwT9iN2ge3LUm1Vg5YBG#artboard-Checklist) | readiness in `scout status` | Every document across tracked programs, by document type or by deadline; recommenders; ready documents and how many programs use them | | AC-13, AC-14 |
| [Profile](https://claude.ai/artifact/3DVwT9iN2ge3LUm1Vg5YBG#artboard-Profile) | `scout profile show`, `scout profile set` | Profile facts with edit; a change re-checks programs and shows what changed; answers given to Scout's questions | | AC-02, AC-10 |
| [New goal](https://claude.ai/artifact/3DVwT9iN2ge3LUm1Vg5YBG#artboard-Goal) | `scout goal --name` | Starts as a copy of an existing goal; marks each must-have Same or Changed; blocks saving when nothing differs | | AC-26 |
| [Essay brief](https://claude.ai/artifact/3DVwT9iN2ge3LUm1Vg5YBG#artboard-Essay) (stretch) | `scout essay` | Prompt with its source, criteria with sources, the student's notes mapped to criteria, feedback per criterion on a local draft, a chat that declines to rewrite | | AC-19, AC-20 |

There is no separate results screen: a search turns into its results in place.

### Build and cut order

Build the demo path first: the API layer, then Search, Program and Overview. Then Setup, Checklist,
Profile and New goal. The essay brief screen only if the stretch feature is built. If week 7 runs
short, cut from the end of that list. The CLI stays complete either way, because the evaluation runs
through it.

### Open questions from the mockup

These change agent behaviour, so settle them before the pieces they touch:

1. Are must-have filters applied before Investigate (cheaper; the mockup shows 18 found, 6 removed,
   12 read) or after it (the CLI example above reads all 18)? Affects Discover.
2. Does a question about a missing fact pause the whole run, or only that program while the rest
   continue (as the mockup shows)? Affects the MCP input request and the LangGraph interrupt.
3. Frontend framework details (React with Vite, or Next.js) and where demo mode is hosted.
