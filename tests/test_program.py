import json
from datetime import timedelta
from pathlib import Path
from typing import get_args

import pytest
from pydantic import TypeAdapter, ValidationError

from scout.schemas import Criterion, Deadline, Document, Program, Requirement

SAMPLE = json.loads((Path(__file__).parent / "fixtures" / "program_p004.json").read_text())
SOURCE = SAMPLE["deadlines"][0]["source"]


def program(**changes):
    return Program.model_validate(SAMPLE | changes)


def test_sample_program_fixture_validates():
    p = program()
    assert p.missing == ["gpa"]
    assert Program.model_validate_json(p.model_dump_json()) == p  # JSON round trip


def test_ac06_missing_criterion_cannot_also_have_requirement():
    with pytest.raises(ValidationError, match="language"):
        program(missing=["language"])  # the sample HAS a language requirement


def test_ac06_funding_none_must_be_marked_missing():
    with pytest.raises(ValidationError, match="funding"):
        program(funding=None)
    assert program(funding=None, missing=["gpa", "funding"]).funding is None


def test_ac06_listed_missing_list_field_must_be_empty():
    with pytest.raises(ValidationError, match="deadlines"):
        program(missing=["deadlines"])  # the sample HAS deadlines


def test_deadline_rejects_abbreviated_timezone():
    with pytest.raises(ValidationError, match="time zone"):
        Deadline(round="R1", date="2027-03-15", timezone="AEDT", source=SOURCE)


def test_deadline_without_time_is_end_of_day_local():
    due = Deadline(round="R1", date="2027-03-15", timezone="Australia/Sydney", source=SOURCE).due_at
    assert (due.hour, due.minute) == (23, 59)
    assert due.utcoffset() == timedelta(hours=11)  # daylight saving time in Sydney in March


def test_page_hash_must_be_sha256():
    page = SAMPLE["pages"][0] | {"content_hash": "md5:abc"}
    with pytest.raises(ValidationError):
        program(pages=[page])


def test_document_kind_must_be_known():
    with pytest.raises(ValidationError):
        Document(kind="portfolio", source=SOURCE)


def test_document_count_must_be_positive():
    with pytest.raises(ValidationError):
        Document(kind="cv", count=0, source=SOURCE)


def test_program_needs_at_least_one_page():
    with pytest.raises(ValidationError):
        program(pages=[])


def test_criterion_names_match_requirement_union():
    mapping = TypeAdapter(Requirement).json_schema()["discriminator"]["mapping"]
    assert set(get_args(Criterion)) == set(mapping)  # no drift between `missing` and requirements


def test_funding_none_is_a_found_fact_not_missing():
    none = {"kind": "none", "source": SOURCE | {"quote": "No scholarships are offered"}}
    assert program(funding=none).funding.kind == "none"  # found, so NOT in `missing`
    with pytest.raises(ValidationError, match="covers"):
        program(funding=none | {"covers": ["tuition"]})
