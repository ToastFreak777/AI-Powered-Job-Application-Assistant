import json

from pathlib import Path
from datetime import date

from src.llm import LocalLLM

import pymupdf

CANDIDATE_PROFILE_SCHEMA = {
    "type": "object",
    "properties": {
        "professional_summary": {"type": "string"},
        "technical_skills": {
            "type": "object",
            "properties": {
                "languages": {"type": "array", "items": {"type": "string"}},
                "frontend": {"type": "array", "items": {"type": "string"}},
                "backend": {"type": "array", "items": {"type": "string"}},
                "databases": {"type": "array", "items": {"type": "string"}},
                "testing_tools": {"type": "array", "items": {"type": "string"}},
                "developer_tools": {"type": "array", "items": {"type": "string"}},
            },
            "required": [
                "languages",
                "frontend",
                "backend",
                "databases",
                "testing_tools",
                "developer_tools",
            ],
        },
        "experience": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "company": {"type": "string"},
                    "position": {"type": "string"},
                    "dates": {"type": "string"},
                    "responsibilities": {"type": "array", "items": {"type": "string"}},
                },
                "required": [
                    "company",
                    "position",
                    "dates",
                    "responsibilities",
                ],
            },
        },
        "projects": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "title": {"type": "string"},
                    "date": {"type": "string"},
                    "description": {"type": "string"},
                    "technical_contributions": {
                        "type": "array",
                        "items": {"type": "string"},
                    },
                    "technologies": {"type": "array", "items": {"type": "string"}},
                    "testing_tools": {"type": "array", "items": {"type": "string"}},
                },
                "required": [
                    "title",
                    "date",
                    "description",
                    "technical_contributions",
                    "technologies",
                    "testing_tools",
                ],
            },
        },
        "education": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "institution": {"type": "string"},
                    "degree": {"type": "string"},
                    "gpa": {"type": "string"},
                    "dates": {"type": "string"},
                },
                "required": [
                    "institution",
                    "degree",
                    "gpa",
                    "dates",
                ],
            },
        },
        "certifications_and_awards": {
            "type": "array",
            "items": {"type": "string"},
        },
    },
    "required": [
        "professional_summary",
        "technical_skills",
        "experience",
        "projects",
        "education",
        "certifications_and_awards",
    ],
}

TEXT_LIST = {"type": "array", "items": {"type": "string"}}
TOP_THREE = {**TEXT_LIST, "maxItems": 3}
SCORE = {"type": "integer", "minimum": 0, "maximum": 100}
CATEGORIES = [
    "required_qualifications",
    "technical_alignment",
    "relevant_experience",
    "preferred_qualifications",
]


def strict_object(properties: dict) -> dict:
    return {"type": "object", "properties": properties, "required": list(properties)}


JOB_ANALYSIS_SCHEMA = strict_object(
    {
        "requirements": {
            "type": "array",
            "items": strict_object(
                {
                    "requirement": {"type": "string"},
                    "mandatory": {"type": "boolean"},
                    "status": {
                        "type": "string",
                        "enum": ["MET", "PARTIAL", "NOT MET", "UNVERIFIED"],
                    },
                    "evidence": {"type": "string"},
                }
            ),
        },
        "initial_resume_impression": {"type": "string"},
        "strengths": TOP_THREE,
        "concerns": TOP_THREE,
        "category_scores": strict_object({name: SCORE for name in CATEGORIES}),
        "llm_recommendation": {
            "type": "string",
            "enum": ["Strong Yes", "Yes", "Maybe", "No", "Strong No"],
        },
        "confidence_score": SCORE,
        "confidence_explanation": {"type": "string"},
        "what_would_change": TEXT_LIST,
        "screening_questions": TEXT_LIST,
        "next_steps": TEXT_LIST,
    }
)


def generate_candidate_profile(resume_text: str) -> dict:
    llm = LocalLLM()
    llm.switch_model("numind/nuextract3:Q6_K")

    prompt = f"""    
    You are a meticulous resume analyst specializing in technical resume
    analysis and structured information extraction.

    Your responsibility is to accurately extract and organize a candidate's
    professional qualifications, technical skills, employment history,
    projects, and education while preserving the information provided
    in the original resume.

    Accuracy, completeness, and fidelity to the source document take
    priority over interpretation, summarization, or embellishment.

    EXTRACTION RULES:

    1. PRESERVE SOURCE INFORMATION
    - Extract all relevant information from the resume.
    - Preserve the original wording whenever possible.
    - Restructure information only when necessary to fit the schema.
    - Never remove, simplify, or generalize specific technical details.
    - Do not invent information or infer unsupported qualifications.
    - Preserve the professional summary verbatim.
    - Preserve exact numerical values, including GPA and percentages.
    - Do not replace specific values with vague descriptions.
    - Preserve the original meaning and wording of project descriptions
    and employment responsibilities.

    2. EMPLOYMENT VS. PROJECTS
    - The experience array must contain actual employment history only.
    - The projects array must contain personal, academic, and independent
    software projects.
    - Never classify a personal software project as employment.
    - Never invent an employer, position, or employment dates.
    - Extract only responsibilities explicitly supported by the resume.
    - Do not invent software engineering responsibilities for non-technical
  employment.

    3. PROJECT EXTRACTION
    - Extract every technical contribution as a separate item.
    - Extract technologies mentioned throughout the project description
    and technical contributions.
    - Do not omit technologies simply because they appear outside
    the description field.
    - Only include technologies explicitly supported by the resume.
    - Do not add technologies to a project merely because they appear
    in the candidate's general technical skills.
    - Do not confuse database hosting with application hosting.

    4. TECHNICAL SKILLS
    - Categorize technologies according to their actual purpose.
    - Do not duplicate technologies across categories unless there is
    a clear reason.
    - Do not classify generic concepts such as cookies, authentication,
    or responsive design as technologies.
    - Use the most appropriate category for each technology.

    5. TESTING EXTRACTION
    - Extract testing frameworks and tools into testing_tools.
    - Examples include Pytest, Jest, and React Testing Library.
    - Do not classify testing practices such as unit testing,
    integration testing, or test coverage as testing tools.
    - Preserve testing practices, methodologies, and coverage
    information in the relevant technical contribution.

    6. EDUCATION, CERTIFICATIONS, AND AWARDS
    - Preserve institution names, degree titles, GPA values, and dates.
    - Extract certifications and actual awards or distinctions
    into certifications_and_awards.
    - Do not classify ordinary coursework, projects, or participation
    as certifications or awards.

    7. MISSING INFORMATION
    - Use empty strings or empty arrays for genuinely absent data,
    as appropriate to the schema.
    - Never guess missing information.
    - Do not replace exact information with vague approximations.
    - Do not create information to fill empty fields.

    8. OUTPUT
    - Return only valid JSON matching the provided schema.
    - Include every required property.
    - Use the correct data type for every property.
    - Do not include explanations, Markdown, or additional properties.
    - Do not wrap the JSON in code fences.

    9. AVOID DUPLICATION AND PRESERVE ALL BULLETS
    - Technical contributions must preserve the specific engineering
    contributions described in the resume.
    - Do not simply repeat the project description as a technical
    contribution.
    - Do not remove a contribution because similar information appears
    in the description.
    - Do not omit any original project bullet points.
    - Each original bullet point must be represented in an appropriate
    field, even if its information is also represented elsewhere.
    - Do not merge separate technical contributions into one item.
    - Do not split a single contribution into multiple items unless
    necessary to represent distinct information.


    Resume:

    {resume_text}
    """

    current_date = date.today().strftime("%B %d, %Y")
    prompt = prompt.replace("{{current_date}}", current_date)

    response = llm.chat(
        prompt,
        system_prompt="You are an expert resume analyst.",
        format=CANDIDATE_PROFILE_SCHEMA,
    )
    return json.loads(response.message.content)


def extract_resume_text(file_path: str) -> str:
    with pymupdf.open(file_path) as document:
        return "\n".join(page.get_text(sort=False) for page in document)


def load_candidate_profile(file_path: str) -> dict:
    with Path(file_path).open("r", encoding="utf-8") as file:
        return json.load(file)


def validate_candidate_profile(profile: dict) -> None:
    if not profile.get("professional_summary"):
        raise ValueError("Missing professional summary.")

    if not profile.get("experience"):
        raise ValueError("Missing employment history.")

    if not profile.get("projects"):
        raise ValueError("Missing projects.")

    education = profile.get("education", [])

    if not education:
        raise ValueError("Missing education.")

    # (improvement) check if GPA is a number and within range 0.0 to 4.0
    if education[0].get("gpa") != "3.8":
        # raise ValueError("Incorrect GPA extracted.")
        print("Warning: GPA does not match expected value.")

    for project in profile["projects"]:
        if not project.get("title"):
            raise ValueError("Project is missing a title.")

        if not project.get("description"):
            raise ValueError(
                f"Project '{project.get('title')}' is missing a description."
            )


def evaluate_job(llm: LocalLLM, candidate_profile: dict, job_description: str) -> dict:
    prompt = """
    You are an experienced technical hiring manager deciding whether to interview a candidate. 
    
    Today's date is {{current_date}}.

    Judge the candidate against this job's actual responsibilities and level. 
    Be direct and critical. You are not a career coach.

    ### RULES
    - Use only the candidate profile and job description. Never invent experience.
    - A listed skill is weaker evidence than one shown in a project or job.
    - Personal projects count, but are not professional production experience.
    - Mark each requirement: MET (shown), PARTIAL (only listed, or indirect), 
    NOT MET (the profile shows they don't meet it) or UNVERIFIED (no information either way).
    - UNVERIFIED eligibility items such as citizenship do not affect scores. List them as screening questions.
    - Prefer demonstrated engineering depth (architecture, testing, deployment, measurable outcomes) over surface-level experience.
    - Evaluate as a hiring manager doing an initial resume screen: what would make you advance, hesitate, or reject.
    - Do not give credit just for meeting some requirements — judge overall competitiveness for the role.
    - Only suggest improvements that would meaningfully change the hiring decision.
    - A role with an end date before today is past employment, not a current job.

    ### SCORING
    Score each category 0-100:
    - required: mandatory qualifications (weight 40%)
    - technical: depth of evidence for the role's main technologies (weight 25%)
    - experience: how closely past work matches the job's duties (weight 25%)
    - preferred: preferred qualifications only (weight 10%)

    90+ exceptional, 80s strong, 70s good with gaps, 60s partial, 40-59 weak, below 40 very poor.

    ### HIRING DECISION
    Base your recommendation primarily on the required and experience scores, while still considering technical and preferred.
    
    Guidelines (not rigid rules):
    - Strong Yes: Strong required + experience scores, no critical gaps
    - Yes: Solid required + experience, only minor gaps
    - Maybe: Mixed scores or some meaningful gaps
    - No: Weak required or experience, or clear mandatory gaps
    - Strong No: Multiple critical gaps or very weak core scores

    A clearly unmet mandatory requirement should usually result in a negative decision, even if other scores look decent.
    Your decision should reflect whether you would realistically advance the candidate to an interview.

    ### OUTPUT (in this order)
    1. Requirements: status and one line of evidence for each
    2. Initial resume impression (30-second read)
    3. Strengths (max 3)
    4. Concerns (max 3)
    5. Category scores
    6. Overall recommendation: Strong Yes / Yes / Maybe / No / Strong No
    7. Confidence (0-100) and one sentence why
    8. What would change the outcome
    9. Screening questions and next steps
    """

    current_date = date.today().strftime("%B %d, %Y")
    prompt = prompt.replace("{{current_date}}", current_date)

    user_prompt = f"""
    Candidate Profile:
    {json.dumps(candidate_profile, indent=2)}

    Job Description:
    {job_description}
    """
    response = llm.chat(
        user_prompt,
        system_prompt=prompt,
        format=JOB_ANALYSIS_SCHEMA,
    )

    msg = response.message
    thinking = getattr(msg, "thinking", "") or ""
    content = msg.content or ""

    # Consider saving responses to a file for debugging or analysis
    # e.g think.txt, content.txt

    # print("\n========== GENERATION DIAGNOSTICS ==========")
    # print("Done reason:", response.done_reason)
    # print("Thinking length:", len(thinking))
    # print("Content length:", len(content))
    # print("Thinking preview:", repr(thinking))
    # print("Content preview:", repr(content))
    # print("Thinking preview:", repr(thinking[:500]))
    # print("Content preview:", repr(content[:500]))

    # print("\n========== MODEL DIAGNOSTICS ==========")
    # print(f"Model: {llm.model}")
    # print(f"Done: {response.done}")
    # print(f"Done reason: {response.done_reason}")
    # print(f"Output length: {len(response.message.content)} characters")
    # print("========== RAW MODEL OUTPUT ==========")
    # print(response.message.content)
    # print("========== END RAW OUTPUT ==========\n")

    if response.done_reason == "length":
        raise RuntimeError("Output hit num_predict budget before finishing")
    return json.loads(response.message.content)


def extract_job_info(job_description: str, fields: list[str]) -> dict:
    pass
