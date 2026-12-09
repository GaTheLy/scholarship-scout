"""Shared data shapes: the contract between the agent, the MCP servers, storage and evaluation.

Change only with Abel's approval and a decision record (see CLAUDE.md).
"""

import datetime as dt
from typing import Annotated, Literal
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from pydantic import (
    AfterValidator,
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    HttpUrl,
    model_validator,
)


class StrictModel(BaseModel):
    """Base for every schema: unknown fields are an error, not silently dropped."""

    model_config = ConfigDict(extra="forbid")


class Source(StrictModel):
    """Where a fact came from. Every extracted value carries one."""

    url: HttpUrl
    quote: str = Field(min_length=1)
    page: int | None = Field(default=None, ge=1)  # PDFs only
    retrieved_at: AwareDatetime  # a datetime without a time zone is rejected


CountryCode = Annotated[str, Field(pattern=r"^[A-Z]{2}$")]  # ISO 3166-1 alpha-2, e.g. "ID"


def _check_zone(name: str) -> str:
    try:
        ZoneInfo(name)
    except (ZoneInfoNotFoundError, ValueError):
        raise ValueError(f"unknown time zone {name!r}; use an IANA name like 'Asia/Taipei'")
    return name


# Shared vocabulary: requirements and the profile must use exactly the same names.
TimeZoneName = Annotated[str, AfterValidator(_check_zone)]  # IANA, e.g. "Australia/Sydney"
LanguageTest = Literal["IELTS", "TOEFL_IBT", "PTE_ACADEMIC", "DUOLINGO"]
DocumentKind = Literal[
    "transcript",
    "cv",
    "recommendation_letter",
    "statement_of_purpose",
    "passport",
    "language_certificate",
    "other",
]


# --- One value shape per criterion ---------------------------------------------------------


class GpaValue(StrictModel):
    min: float = Field(gt=0)
    scale: float = Field(gt=0)

    @model_validator(mode="after")
    def _min_within_scale(self):
        if self.min > self.scale:
            raise ValueError(f"min GPA {self.min} exceeds scale {self.scale}")
        return self


class MinimumScore(StrictModel):
    test: LanguageTest
    min_overall: float = Field(ge=0)
    min_band: float | None = Field(default=None, ge=0)  # e.g. "no band below 6.0"


class LanguageValue(StrictModel):
    any_of: list[MinimumScore] = Field(min_length=1)  # met if ANY one test passes


class ExperienceValue(StrictModel):
    min_years: float = Field(ge=0)


class NationalityValue(StrictModel):
    allowed: list[CountryCode] | None = None
    excluded: list[CountryCode] | None = None

    @model_validator(mode="after")
    def _exactly_one_list(self):
        if (self.allowed is None) == (self.excluded is None):
            raise ValueError("set exactly one of 'allowed' or 'excluded'")
        return self


class AgeValue(StrictModel):
    min_age: int | None = Field(default=None, ge=0)
    max_age: int | None = Field(default=None, ge=0)
    as_of: dt.date | None = None  # e.g. "under 35 on 1 January 2027"

    @model_validator(mode="after")
    def _at_least_one_bound(self):
        if self.min_age is None and self.max_age is None:
            raise ValueError("set 'min_age', 'max_age' or both")
        return self


class FieldValue(StrictModel):
    fields: list[str] = Field(min_length=1)
    related_accepted: bool = False  # "or a related field": judged by the model later


class OtherValue(StrictModel):
    text: str = Field(min_length=1)  # anything without its own shape yet (e.g. HSK)


# --- Requirements: `criterion` decides which value shape applies -----------------------------


class GpaRequirement(StrictModel):
    criterion: Literal["gpa"]
    value: GpaValue
    source: Source


class LanguageRequirement(StrictModel):
    criterion: Literal["language"]
    value: LanguageValue
    source: Source


class ExperienceRequirement(StrictModel):
    criterion: Literal["experience"]
    value: ExperienceValue
    source: Source


class NationalityRequirement(StrictModel):
    criterion: Literal["nationality"]
    value: NationalityValue
    source: Source


class AgeRequirement(StrictModel):
    criterion: Literal["age"]
    value: AgeValue
    source: Source


class FieldRequirement(StrictModel):
    criterion: Literal["field"]
    value: FieldValue
    source: Source


class OtherRequirement(StrictModel):
    criterion: Literal["other"]
    value: OtherValue
    source: Source


Requirement = Annotated[
    GpaRequirement
    | LanguageRequirement
    | ExperienceRequirement
    | NationalityRequirement
    | AgeRequirement
    | FieldRequirement
    | OtherRequirement,
    Field(discriminator="criterion"),
]


# --- Program: one program or scholarship, every value with its source -----------------------


class Funding(StrictModel):
    kind: Literal["full", "partial", "tuition_only", "none"]  # "none": the page SAYS no funding
    covers: list[str] = []  # e.g. ["tuition", "living allowance"]; display only
    source: Source

    @model_validator(mode="after")
    def _none_covers_nothing(self):
        if self.kind == "none" and self.covers:
            raise ValueError("funding kind 'none' cannot list what it covers")
        return self


class Deadline(StrictModel):
    round: str = Field(min_length=1)
    date: dt.date
    time: dt.time | None = None  # None: the page gave a date only
    timezone: TimeZoneName
    source: Source

    @property
    def due_at(self) -> dt.datetime:
        """The deadline as an aware datetime; a date-only deadline ends at 23:59 local time."""
        return dt.datetime.combine(self.date, self.time or dt.time(23, 59), ZoneInfo(self.timezone))


class Document(StrictModel):
    kind: DocumentKind
    count: int = Field(default=1, ge=1)  # e.g. 2 recommendation letters
    source: Source


class EssayPrompt(StrictModel):
    prompt: str = Field(min_length=1)
    word_limit: int | None = Field(default=None, ge=1)
    criteria: list[str] = []  # the funder's selection criteria, if stated
    source: Source


class PageSnapshot(StrictModel):
    """One page Investigate read. The monitor re-fetches it and compares the hash."""

    url: HttpUrl
    content_hash: str = Field(pattern=r"^sha256:[0-9a-f]{64}$")
    retrieved_at: AwareDatetime


Criterion = Literal["gpa", "language", "experience", "nationality", "age", "field", "other"]
MissingField = (
    Criterion | Literal["funding", "deadlines", "documents", "essay_prompts", "application_url"]
)
_LIST_FIELDS = ("deadlines", "documents", "essay_prompts")
_OPTIONAL_FIELDS = ("funding", "application_url")


class Program(StrictModel):
    id: str = Field(pattern=r"^P-\d{3,}$")
    name: str = Field(min_length=1)
    institution: str = Field(min_length=1)
    country: CountryCode
    kind: Literal["degree_program", "scholarship", "both"]
    funding: Funding | None = None
    requirements: list[Requirement] = []
    deadlines: list[Deadline] = []
    documents: list[Document] = []
    essay_prompts: list[EssayPrompt] = []
    application_url: HttpUrl | None = None
    missing: list[MissingField] = []  # searched for, not found (AC-06): never guessed
    pages: list[PageSnapshot] = Field(min_length=1)
    last_checked: AwareDatetime

    @model_validator(mode="after")
    def _missing_is_consistent(self):
        """A field is either found, marked missing, or (for criteria) genuinely not required."""
        found = {r.criterion for r in self.requirements}
        found |= {f for f in _LIST_FIELDS if getattr(self, f)}
        found |= {f for f in _OPTIONAL_FIELDS if getattr(self, f) is not None}
        if both := found & set(self.missing):
            raise ValueError(f"marked missing but present: {sorted(both)}")
        if silent := {f for f in _OPTIONAL_FIELDS if getattr(self, f) is None} - set(self.missing):
            raise ValueError(f"empty but not marked missing: {sorted(silent)}")
        return self


# --- Profile: who the student is (profile.json, local only, git-ignored) --------------------


class Degree(StrictModel):
    level: Literal["bachelor", "master", "phd"]
    field: str = Field(min_length=1)
    graduated: dt.date  # may be in the future (graduating soon)


class ProfileGpa(StrictModel):
    value: float = Field(gt=0)
    scale: float = Field(gt=0)  # kept so it can be normalized to each program's scale (AC-02)

    @model_validator(mode="after")
    def _value_within_scale(self):
        if self.value > self.scale:
            raise ValueError(f"GPA {self.value} exceeds scale {self.scale}")
        return self


class LanguageScore(StrictModel):
    test: LanguageTest
    overall: float = Field(ge=0)
    lowest_band: float | None = Field(default=None, ge=0)  # checks "no band below X"
    taken: dt.date
    expires: dt.date | None = None  # the readiness checklist compares this with deadlines (AC-13)

    @model_validator(mode="after")
    def _expires_after_taken(self):
        if self.expires is not None and self.expires <= self.taken:
            raise ValueError("a test result expires after it was taken")
        return self


class Preparation(StrictModel):
    recommenders_confirmed: int = Field(ge=0)
    documents_ready: list[DocumentKind] = []


class Profile(StrictModel):
    citizenship: CountryCode
    birth_date: dt.date | None = None  # optional: without it, age requirements stay "unknown"
    degree: Degree
    gpa: ProfileGpa
    language_tests: list[LanguageScore] = []
    work_experience_years: float = Field(ge=0)
    preparation: Preparation
    timezone: TimeZoneName
    # Answers to the agent's questions (AC-10) are added with piece 28.


# --- Goal: what one search looks for (goals/<name>.json) ------------------------------------


class Intake(StrictModel):
    year: int = Field(ge=2025, le=2035)
    term: Literal["spring", "summer", "fall", "winter"]


class Goal(StrictModel):
    name: str = Field(pattern=r"^[a-z0-9]+(-[a-z0-9]+)*$")  # also the file name
    # Must-haves: required, and applied as hard filters in code (AC-21, AC-23)
    level: Literal["bachelor", "master", "phd", "short_course"]
    fields: list[str] = Field(min_length=1, max_length=3)
    countries: Annotated[list[CountryCode], Field(min_length=1)] | Literal["anywhere"]
    funding: Literal["full", "partial", "self_funding_ok"]
    intake: Intake
    # Nice-to-haves: only rank the results
    languages: list[str] = ["English"]
    format: list[Literal["full-time", "part-time", "online"]] = []
    exclusions: list[str] = []
    notes: str = ""
    created_at: AwareDatetime
