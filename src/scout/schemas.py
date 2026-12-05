"""Shared data shapes: the contract between the agent, the MCP servers, storage and evaluation.

Change only with Abel's approval and a decision record (see CLAUDE.md).
"""

from datetime import date
from typing import Annotated, Literal

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, HttpUrl, model_validator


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
    test: Literal["IELTS", "TOEFL_IBT", "PTE_ACADEMIC", "DUOLINGO"]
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
    as_of: date | None = None  # e.g. "under 35 on 1 January 2027"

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
