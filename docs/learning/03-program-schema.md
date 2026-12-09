# 03: Program schema

Piece 3, built 5 Dec 2026. Files: `src/scout/schemas.py` (Funding, Deadline, Document,
EssayPrompt, PageSnapshot, Program), `tests/test_program.py`, `tests/fixtures/program_p004.json`.

## In my own words

> Per CLAUDE.md, this section is Abel's to write, after the homework.

- What is a `Program`, and which parts of the system produce, check, store and compare it?
- The three states of a criterion: in `requirements`, in `missing`, or in neither. What verdict does each lead to, and why does that matter?
- Why IANA time zone names instead of "AEDT" or "+11:00"? What does `due_at` do when there's no time?
- Why one hash per page instead of one per program?
- Still fuzzy:

## Decisions to record

`docs/decisions/0006-program-schema.md`: the explicit `missing` list, document kinds + count,
deadline = date + optional time + IANA zone, per-page hashes (`pages`) instead of one `content_hash`.
Also: `Funding.kind` `"none"` (a found fact with a quote) vs `missing: ["funding"]` (not found).

## Homework

Run in `uv run python` from the repo root. Start with:
```python
import json; from scout.schemas import Program, Deadline
s = json.load(open("tests/fixtures/program_p004.json"))
```

**1. Errors from deep inside.** Set `s["deadlines"][0]["source"]["retrieved_at"] = "2026-12-10T08:15:00"`
and run `Program.model_validate(s)`.
*Q: What is the error's location path? Why is that path so useful when the model's output is 3 levels deep?*

**2. The three states.** In the fixture, `language` is in `requirements`, `gpa` is in `missing`,
and `experience` is in neither.
*Q: What should eligibility say for each one, and why would treating `gpa` like `experience` be
the worst failure in the build plan ("confident wrong verdict")?*
Then try `Program.model_validate(s | {"missing": ["language"]})` and `s | {"funding": None}`, and read the errors.

**3. Time zones.**
```python
d = s["deadlines"][0]
for tz in ["Australia/Sydney", "Asia/Taipei"]:
    for date in ["2027-03-15", "2027-07-15"]:
        print(tz, date, Deadline(**(d | {"timezone": tz, "date": date})).due_at)
```
*Q: Why does Sydney's offset change between March and July but Taipei's doesn't? What would go wrong
if we stored "+11:00" instead?* Bonus: try `"Etc/GMT+7"` and check its offset. It's a famous trap.

**4. Fingerprints.**
```python
import hashlib
print("sha256:" + hashlib.sha256(b"Applications close 15 March").hexdigest())
print("sha256:" + hashlib.sha256(b"Applications close 16 March").hexdigest())
```
*Q: One character changed. How much of the hash changed? Why does that make hashes good for the
monitor's "did this page change?" question, and what can't a hash tell you (hint: AC-16, layout-only changes)?*

**5. Find a gap (test first).** `Program.model_validate(s | {"missing": ["gpa", "gpa"]})` is accepted.
Write a failing test in `tests/test_program.py`, then fix `schemas.py`.

**6. Think about it (no code).** Should `Program` reject a `Source` whose `url` isn't one of its
`pages`? The verifier (AC-08) needs every quoted page cached. List one benefit and one risk
(hint: `https://example.org/a` vs `https://example.org/a#fees`). We'll decide before piece 27.

## Resources

- [Pydantic: nested models](https://docs.pydantic.dev/latest/concepts/models/#nested-models).
- [Pydantic: validators](https://docs.pydantic.dev/latest/concepts/validators/): `field_validator` vs `model_validator`.
- [Pydantic: error types](https://docs.pydantic.dev/latest/errors/errors/): what `extra_forbidden`, `missing` and the rest mean.
- [Python `zoneinfo`](https://docs.python.org/3/library/zoneinfo.html): IANA time zones in the standard library.
- [List of tz database time zones](https://en.wikipedia.org/wiki/List_of_tz_database_time_zones): the names we accept, and the `Etc/GMT` sign quirk.
- [Python `hashlib`](https://docs.python.org/3/library/hashlib.html): SHA-256.

**Interview questions this piece answers:** How do you tell "not required" from "not found"? Why
validate time zones? Why hash per page? How does nesting make validation errors easy to locate?
