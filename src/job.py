from dataclasses import dataclass, field

WEIGHTS = {
    "required_qualifications": 0.40,
    "technical_alignment": 0.25,
    "relevant_experience": 0.25,
    "preferred_qualifications": 0.10,
}


def calculate_match_score(category_scores: dict[str, float]) -> float:
    return round(
        sum(category_scores[category] * weight for category, weight in WEIGHTS.items()),
        2,
    )


# May seperate the ai fields from the job class
@dataclass
class JobAnalysis:
    model: str | None = None
    # Overall weighted candidate-to-job score, from 0-100
    match_score: float | None = None
    # Calculated based match_score
    hiring_decision: str | None = None
    # Based on the analysis. Possible values: Strong Yes, Yes, Maybe, No, Strong No
    llm_recommendation: str | None = None

    # How confident the model is that is evaluation is reliable
    confidence_score: float | None = None
    confidence_explanation: str | None = None

    requirements: list[dict] = field(default_factory=list)
    category_scores: dict[str, float] = field(default_factory=dict)

    initial_resume_impression: str | None = None

    strengths: list[str] = field(default_factory=list)
    concerns: list[str] = field(default_factory=list)

    what_would_change: list[str] = field(default_factory=list)
    screening_questions: list[str] = field(default_factory=list)
    next_steps: list[str] = field(default_factory=list)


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

    analysis: JobAnalysis | None = None

    job_url: str | None = None
    source: str = "LinkedIn"
