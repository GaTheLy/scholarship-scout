import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from scout.schemas import Goal, Profile

FIXTURES = Path(__file__).parent / "fixtures"
PROFILE = json.loads((FIXTURES / "profile_sample.json").read_text())
GOAL = json.loads((FIXTURES / "goal_masters_2027.json").read_text())


def profile(**changes):
    return Profile.model_validate(PROFILE | changes)


def goal(**changes):
    return Goal.model_validate(GOAL | changes)


# --- Profile ---------------------------------------------------------------------------------


def test_profile_sample_validates():
    p = profile()
    assert Profile.model_validate_json(p.model_dump_json()) == p  # JSON round trip
    without_birth_date = {k: v for k, v in PROFILE.items() if k != "birth_date"}
    assert Profile.model_validate(without_birth_date).birth_date is None  # optional


def test_ac01_missing_profile_field_is_named():
    data = {k: v for k, v in PROFILE.items() if k != "gpa"}
    with pytest.raises(ValidationError) as err:
        Profile.model_validate(data)
    assert [e["loc"] for e in err.value.errors()] == [("gpa",)]


@pytest.mark.parametrize("country", ["Indonesia", "id", "IDN"])
def test_profile_citizenship_must_be_iso(country):
    with pytest.raises(ValidationError):
        profile(citizenship=country)


def test_profile_timezone_must_be_iana():
    with pytest.raises(ValidationError, match="time zone"):
        profile(timezone="WIB")


def test_profile_gpa_cannot_exceed_scale():
    with pytest.raises(ValidationError, match="scale"):
        profile(gpa={"value": 3.9, "scale": 3.0})


def test_language_score_expires_after_taken():
    test = PROFILE["language_tests"][0] | {"expires": "2026-01-01"}  # before it was taken
    with pytest.raises(ValidationError, match="expires"):
        profile(language_tests=[test])


def test_documents_ready_uses_document_kinds():
    with pytest.raises(ValidationError):
        profile(preparation={"recommenders_confirmed": 1, "documents_ready": ["portfolio"]})


# --- Goal ------------------------------------------------------------------------------------


def test_goal_sample_validates():
    g = goal()
    assert Goal.model_validate_json(g.model_dump_json()) == g


@pytest.mark.parametrize("must_have", ["level", "fields", "countries", "funding", "intake"])
def test_ac21_goal_requires_each_must_have(must_have):
    data = {k: v for k, v in GOAL.items() if k != must_have}
    with pytest.raises(ValidationError) as err:
        Goal.model_validate(data)
    assert [e["loc"] for e in err.value.errors()] == [(must_have,)]


def test_goal_countries_anywhere_or_iso_codes():
    assert goal(countries="anywhere").countries == "anywhere"
    assert goal(countries=["AU", "SG"]).countries == ["AU", "SG"]
    for bad in (["Australia"], "everywhere", []):
        with pytest.raises(ValidationError):
            goal(countries=bad)


def test_goal_fields_one_to_three():
    for bad in ([], ["AI", "ML", "Data Science", "Robotics"]):
        with pytest.raises(ValidationError):
            goal(fields=bad)


@pytest.mark.parametrize("name", ["Masters 2027", "masters_2027", "-masters", "masters-"])
def test_goal_name_is_a_slug(name):
    with pytest.raises(ValidationError):
        goal(name=name)
