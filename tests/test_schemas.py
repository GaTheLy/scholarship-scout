import pytest
from pydantic import TypeAdapter, ValidationError

from scout.schemas import LanguageRequirement, Requirement, Source

REQUIREMENT = TypeAdapter(Requirement)

SOURCE = {
    "url": "https://example.org/msc-ai/requirements.pdf",
    "quote": "IELTS Academic with an overall score of at least 6.5",
    "page": 3,
    "retrieved_at": "2026-12-10T08:15:00Z",
}


def test_source_rejects_naive_datetime():
    with pytest.raises(ValidationError, match="timezone"):
        Source(**{**SOURCE, "retrieved_at": "2026-12-10T08:15:00"})


def test_source_rejects_unknown_field():
    data = {k: v for k, v in SOURCE.items() if k != "quote"} | {"qoute": "typo"}
    with pytest.raises(ValidationError) as err:
        Source(**data)
    assert {e["type"] for e in err.value.errors()} == {"missing", "extra_forbidden"}


def test_source_page_must_be_positive():
    with pytest.raises(ValidationError):
        Source(**{**SOURCE, "page": 0})


def test_requirement_picks_model_by_criterion():
    req = REQUIREMENT.validate_python(
        {
            "criterion": "language",
            "value": {"any_of": [{"test": "IELTS", "min_overall": 6.5}]},
            "source": SOURCE,
        }
    )
    assert isinstance(req, LanguageRequirement)


def test_requirement_rejects_value_of_another_criterion():
    with pytest.raises(ValidationError):
        REQUIREMENT.validate_python(
            {"criterion": "gpa", "value": {"test": "IELTS", "min_overall": 6.5}, "source": SOURCE}
        )


def test_gpa_min_cannot_exceed_scale():
    with pytest.raises(ValidationError, match="scale"):
        REQUIREMENT.validate_python(
            {"criterion": "gpa", "value": {"min": 4.5, "scale": 4.0}, "source": SOURCE}
        )


@pytest.mark.parametrize("value", [{}, {"allowed": ["ID"], "excluded": ["KR"]}])
def test_nationality_needs_exactly_one_list(value):
    with pytest.raises(ValidationError):
        REQUIREMENT.validate_python({"criterion": "nationality", "value": value, "source": SOURCE})


@pytest.mark.parametrize("code", ["id", "Indonesia", "IDN"])
def test_country_code_must_be_iso(code):
    with pytest.raises(ValidationError):
        REQUIREMENT.validate_python(
            {"criterion": "nationality", "value": {"allowed": [code]}, "source": SOURCE}
        )


def test_language_any_of_sample():
    data = {
        "criterion": "language",
        "value": {
            "any_of": [
                {"test": "IELTS", "min_overall": 6.5, "min_band": 6.0},
                {"test": "TOEFL_IBT", "min_overall": 90},
            ]
        },
        "source": SOURCE,
    }
    req = REQUIREMENT.validate_python(data)
    assert [t.test for t in req.value.any_of] == ["IELTS", "TOEFL_IBT"]
    assert REQUIREMENT.validate_json(REQUIREMENT.dump_json(req)) == req  # JSON round trip


def test_requirement_json_schema_exports():
    schema = REQUIREMENT.json_schema()
    assert set(schema["discriminator"]["mapping"]) == {
        "gpa",
        "language",
        "experience",
        "nationality",
        "age",
        "field",
        "other",
    }
