# 02: Source + Requirement schemas (Pydantic)

Piece 2, built 5 Dec 2026. Files: `src/scout/schemas.py`, `tests/test_schemas.py`.
New dependency: `pydantic` (runtime, in `dependencies`).

## In my own words

> Per CLAUDE.md, this section is Abel's to write, after the homework.

- What do `Source` and `Requirement` represent, and who uses them (agent, verifier, tracker, eval)?
- What does Pydantic do when you create an object? Why validate the model's output at all?
- What is a discriminated union, and why one value model per criterion instead of `value: dict`?
- Why reject time-zone-less datetimes, unknown fields, and country names?
- Why `any_of` for language tests?
- Still fuzzy:

## Decisions to record

`docs/decisions/0005-requirement-schema.md`: discriminated union, `any_of`, ISO country codes,
strict validation (`extra="forbid"`, `AwareDatetime`).

## Homework

Run these in `uv run python` from the repo root (nothing here changes files except exercise 6).

**1. Naive vs aware datetimes.**
```python
from scout.schemas import Source
Source(url="https://example.org", quote="x", retrieved_at="2026-12-10T08:15:00")
Source(url="https://example.org", quote="x", retrieved_at="2026-12-10T08:15:00+07:00")
```
*Q: What does the error say? Why does a missing time zone matter for a deadline in Sydney when
you are in another time zone?*

**2. Strict vs forgiving.** Make the typo `qoute=` and read both errors you get. Then define a
throwaway `class Loose(BaseModel): quote: str` and try `Loose(quote="a", qoute="b")`.
*Q: What happened to `qoute` in each case? Which behaviour do you want for LLM output, and why?*

**3. Why the discriminator helps.**
```python
from pydantic import TypeAdapter
from scout.schemas import Requirement
src = {"url": "https://example.org", "quote": "x", "retrieved_at": "2026-12-10T08:15:00Z"}
TypeAdapter(Requirement).validate_python({"criterion": "gpa", "value": {"test": "IELTS", "min_overall": 6.5}, "source": src})
```
Count the errors. Now remove `Field(discriminator="criterion")` from `Requirement` in a scratch
copy (or just imagine it), and read the docs' "Discriminated unions" section.
*Q: Without the discriminator, Pydantic tries every member of the union. What would the error
message look like, and why is the discriminated version faster and clearer?*

**4. Read what the LLM will see.**
```python
import json; print(json.dumps(TypeAdapter(Requirement).json_schema(), indent=2))
```
*Q: Find `discriminator`, `$defs` and `GpaValue`. Which of our checks show up in the schema
(`minimum`, `pattern`, `enum`…), and which don't (hint: `min <= scale`)? What does that mean for
validating the model's output after it answers?*

**5. Pydantic changes data, too.** `Source(url="https://Example.org", quote="x", retrieved_at="2026-12-10T08:15:00Z").url`
*Q: What came back? Why could this matter when the verifier looks up a cached page by URL?*

**6. Find and fix a gap (test first).** `AgeValue(min_age=40, max_age=30)` is accepted today, and so is
`NationalityValue(allowed=[])`. Write a failing test for each in `tests/test_schemas.py`,
then fix `schemas.py` until `uv run pytest` passes.
*Q: Why write the test before the fix?*

## Resources

**Pydantic (official)**
- [Models](https://docs.pydantic.dev/latest/concepts/models/): `BaseModel`, validation, `model_dump`.
- [Unions → Discriminated unions](https://docs.pydantic.dev/latest/concepts/unions/): the core idea of this piece.
- [Validators](https://docs.pydantic.dev/latest/concepts/validators/): `model_validator(mode="after")`.
- [Configuration](https://docs.pydantic.dev/latest/concepts/config/): `extra="forbid"` and friends.
- [Pydantic types](https://docs.pydantic.dev/latest/api/types/): `AwareDatetime`, `HttpUrl`.
- [TypeAdapter](https://docs.pydantic.dev/latest/concepts/type_adapter/): validating a type that isn't a class (our `Requirement`).
- [JSON Schema](https://docs.pydantic.dev/latest/concepts/json_schema/): how schemas become the LLM's output contract.

**Background**
- [JSON Schema: getting started](https://json-schema.org/learn/getting-started-step-by-step): the format the LLM and MCP tools read.
- [Python `datetime`: aware and naive objects](https://docs.python.org/3/library/datetime.html).
- [ISO 3166-1 alpha-2 codes](https://en.wikipedia.org/wiki/ISO_3166-1_alpha-2): the country codes we use.

**Interview questions this piece answers:** Why Pydantic over dataclasses? What's a discriminated
union? Why validate LLM output? Which checks can JSON Schema express, and which only run in code?
