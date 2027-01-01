import pytest

from pathlib import Path

from main import (
    preprocess_job,
    parse_job_name,
    parse_company,
    parse_job_type,
    parse_metadata,
    parse_salary,
    parse_pay_type,
)


@pytest.fixture
def job_data():
    fp = Path(__file__).parent.parent / "samples" / "linkedin.txt"
    with open(fp, "r", encoding="utf-8") as file:
        return file.read()


@pytest.fixture
def metadata(job_data):
    metadata, _ = preprocess_job(job_data)
    return metadata


@pytest.fixture
def description(job_data):
    _, description = preprocess_job(job_data)
    return description


def test_preprocess_job(job_data):
    metadata, description = preprocess_job(job_data)

    assert metadata[:3] == [
        "Company logo for, Example Financial Group.",
        "Example Financial Group",
        "Associate, Full-Stack Developer",
    ]

    assert description.startswith("About the job\nJob Description")
    assert "The Associate, Full-Stack Developer joins" in description
    assert "Set alert for similar jobs" not in description


def test_preprocess_job_missing_header():
    with pytest.raises(ValueError, match="Could not find the job header"):
        preprocess_job("")


def test_preprocess_job_missing_description():
    text = (
        "Company logo for, Example Financial Group.\n"
        "Example Financial Group\n"
        "Associate, Full-Stack Developer\n"
        "Take the next step in your job search\n"
    )
    with pytest.raises(ValueError, match="Could not find the job description"):
        preprocess_job(text)


def test_parse_job_name(metadata):
    assert parse_job_name(metadata) == "Associate, Full-Stack Developer"


def test_parse_job_name_empty():
    assert parse_job_name([]) is None


def test_parse_company(metadata):
    assert parse_company(metadata) == "Example Financial Group"


def test_parse_company_empty():
    assert parse_company([]) is None


def test_parse_job_type(metadata):
    assert parse_job_type(metadata) == ["On-site", "Full-time"]


def test_parse_metadata(metadata):
    location, date_posted, applicant_count = parse_metadata(metadata)
    assert location == ["Sample City", "XX"]
    assert date_posted == "1 hour ago"
    assert applicant_count == "Over 20 people clicked apply"


def test_parse_metadata_empty():
    location, date_posted, applicant_count = parse_metadata([])
    assert location == []
    assert date_posted is None
    assert applicant_count is None


def test_parse_salary(metadata):
    min_salary, max_salary = parse_salary(metadata)
    assert min_salary == 65000
    assert max_salary == 70000


def test_parse_salary_empty():
    min_salary, max_salary = parse_salary([])
    assert min_salary is None
    assert max_salary is None


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        (["$25/hr - $35/hr"], "Hourly"),
        (["$5,000/month - $7,000/month"], "Monthly"),
        (["$65K/year - $70K/year"], "Salary"),
        ([], None),
    ],
)
def test_parse_pay_type(text, expected):
    assert parse_pay_type(text) == expected


def test_pay_type_empty():
    assert parse_pay_type([]) is None


# def test_get_ai_analysis():
