# 04: Profile + Goal schemas

Piece 4, built 9 Dec 2026. Files: `src/scout/schemas.py` (shared vocabulary; Degree, ProfileGpa,
LanguageScore, Preparation, Profile, Intake, Goal), `tests/test_profile_goal.py`,
`tests/fixtures/profile_sample.json`, `tests/fixtures/goal_masters_2027.json`.

## In my own words

> Per CLAUDE.md, this section is Abel's to write, after the homework.

- What does `Profile` hold, what does `Goal` hold, and why are they separate?
- Why must the profile and the requirements share `LanguageTest`, `DocumentKind`, `CountryCode` and `TimeZoneName`?
- Must-haves vs nice-to-haves in a Goal: what does each do in a search?
- Why is `birth_date` optional, and what happens to age requirements without it?
- Still fuzzy:

## Decisions to record

`docs/decisions/0008-profile-goal-schema.md`: optional `birth_date`, `lowest_band`, shared
vocabulary between requirements and profile, answers (AC-10) deferred to piece 28.

## Homework

Run in `uv run python` from the repo root:
```python
import json; from scout.schemas import Profile, Goal
p = json.load(open("tests/fixtures/profile_sample.json"))
g = json.load(open("tests/fixtures/goal_masters_2027.json"))
```

**1. One vocabulary.** Try `Profile.model_validate(p | {"language_tests": [p["language_tests"][0] | {"test": "TOEFL"}]})`.
*Q: Why is "TOEFL" rejected even though it's a real test? What bug would appear in week 4 if the
profile allowed "TOEFL" while requirements used "TOEFL_IBT"?*

**2. AC-01 from the error object.** Remove two fields (`gpa` and `timezone`) and catch the error:
```python
from pydantic import ValidationError
try: Profile.model_validate({k: v for k, v in p.items() if k not in ("gpa", "timezone")})
except ValidationError as e: print([x["loc"] for x in e.errors()])
```
*Q: How would `scout init` use this list to name each missing field, as AC-01 asks?*

**3. Age is harder than it looks (test first).** In a scratch file, write
`age_on(birth: date, on: date) -> int` plus tests for: the day before a birthday, the birthday
itself, and someone born on 29 February.
*Q: Why is `(on - birth).days // 365` wrong? You'll need this exact function in piece 25.*

**4. "anywhere" or a list.** `print(json.dumps(Goal.model_json_schema()["properties"]["countries"], indent=2))`
*Q: Find the `anyOf`. How will the goal normalizer (piece 18) learn from this that "anywhere" is
allowed but `[]` isn't?*

**5. Privacy check.** Run `git check-ignore -v profile.json drafts/x.md .env`.
*Q: Which `.gitignore` line protects each one? If your real profile were committed by mistake,
why isn't deleting it in the next commit enough?*

**6. Duplication: worth removing?** `GpaValue._min_within_scale` and `ProfileGpa._value_within_scale`
do almost the same thing. Argue for keeping them separate *and* for merging them, then pick one.

## Resources

- [Pydantic: fields and constraints](https://docs.pydantic.dev/latest/concepts/fields/): `Field(min_length=…)` inside `Annotated`.
- [Pydantic: validators](https://docs.pydantic.dev/latest/concepts/validators/): `AfterValidator`, which makes `TimeZoneName` a reusable type.
- [Pydantic: unions](https://docs.pydantic.dev/latest/concepts/unions/): how `list | Literal["anywhere"]` is resolved.
- [Pydantic: validation errors](https://docs.pydantic.dev/latest/errors/validation_errors/): what `loc`, `type` and `msg` mean.
- [git check-ignore](https://git-scm.com/docs/git-check-ignore): proving a file can't be committed.

**Interview questions this piece answers:** How do you keep two sides of a comparison in the same
vocabulary? How are personal data kept out of git? Which goal fields are filters and which only rank?
