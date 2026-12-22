from dataclasses import dataclass, field


@dataclass
class Job:
    name: str | None = None
    company: str | None = None
    job_types: list[str] = field(default_factory=list)
    location: list[str] = field(default_factory=list)
    date_posted: str | None = None
    applicant_count: str | None = None
    min_salary: float | None = None
    max_salary: float | None = None
    pay_type: str | None = None
    ai_rating: float | None = None
    job_url: str | None = None
    source: str = "LinkedIn"
