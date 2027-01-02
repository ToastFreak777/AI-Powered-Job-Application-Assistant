import logging
import re
import sys
from json import JSONDecodeError
from urllib.parse import urlparse

from dotenv import load_dotenv
from notion_client.errors import APIResponseError
from ollama import RequestError, ResponseError

from src.candidate import evaluate_job, load_candidate_profile
from src.job import Job, JobAnalysis, calculate_match_score
from src.llm import LocalLLM
from src.logger import configure_logging
from src.notion import send_to_notion

logger = logging.getLogger(__name__)


def parse_job_name(text: list[str]) -> str | None:
    if len(text) > 2 and text[0].startswith("Company logo for,"):
        return text[2].strip()

    return None


def parse_company(text: list[str]) -> str | None:
    if len(text) > 1 and text[0].startswith("Company logo for,"):
        return text[1].strip()

    return None


def parse_job_type(text: list[str]) -> list[str]:
    known_types = {
        "Full-time",
        "Part-time",
        "On-site",
        "Remote",
        "Hybrid",
        "Contract",
        "Temporary",
        "Internship",
        "Government",
        "On-Call",
        "Volunteer",
    }

    return list(dict.fromkeys(line for line in text if line in known_types))


def parse_metadata(text: list[str]) -> tuple[list[str], str | None, str | None]:
    if len(text) <= 3 or not text[0].startswith("Company logo for,"):
        return [], None, None

    parts = [part.strip() for part in text[3].split("·")]

    location = (
        [part.strip() for part in parts[0].split(",") if part.strip()]
        if len(parts) > 0
        else []
    )

    date_posted = parts[1] if len(parts) > 1 else None
    applicant_count = parts[2] if len(parts) > 2 else None

    return location, date_posted, applicant_count


def parse_salary(text: list[str]) -> tuple[float | None, float | None]:
    pattern = re.compile(
        r"\$(\d[\d,]*(?:\.\d+)?)\s*([Kk])?"
        r"(?:\s*/\s*(?:yr|year|hr|hour|month))?"
        r"\s*[-–—]\s*"
        r"\$(\d[\d,]*(?:\.\d+)?)\s*([Kk])?",
        re.IGNORECASE,
    )

    for line in text:
        match = pattern.search(line)

        if match:
            min_salary = float(match.group(1).replace(",", ""))
            max_salary = float(match.group(3).replace(",", ""))

            if match.group(2):
                min_salary *= 1000
            if match.group(4):
                max_salary *= 1000

            return min_salary, max_salary

    return None, None


def parse_pay_type(text: list[str]) -> str | None:
    for line in text:
        line = line.lower()

        if "/hr" in line or "/hour" in line:
            return "Hourly"

        if "/month" in line:
            return "Monthly"

        if "/yr" in line or "/year" in line:
            return "Salary"

    return None


def preprocess_job(text: str) -> list[str]:
    lines = [line.strip() for line in text.splitlines() if line.strip()]

    start = None
    end = None

    for i, line in enumerate(lines):
        if line.startswith("Company logo for,"):
            start = i
        elif start is not None and line == "Take the next step in your job search":
            end = i
            break

    if start is None or end is None:
        raise ValueError("Could not find the job header")

    metadata = lines[start:end]

    description_start = next(
        (
            i
            for i, line in enumerate(lines[end + 1 :], start=end + 1)
            if line == "About the job"
        ),
        None,
    )

    if description_start is None:
        raise ValueError("Could not find the job description")

    description_end = next(
        (
            i
            for i, line in enumerate(
                lines[description_start + 1 :],
                start=description_start + 1,
            )
            if line == "Set alert for similar jobs"
        ),
        len(lines),
    )

    description = "\n".join(lines[description_start:description_end])
    return metadata, description


def get_ai_analysis(job: Job, description: str) -> JobAnalysis:
    llm = LocalLLM()
    candidate_profile = load_candidate_profile("data/candidate_profile.json")
    response = evaluate_job(llm, candidate_profile, description)

    job.analysis = JobAnalysis(
        llm.model,
        calculate_match_score(response["category_scores"]),
        None,
        response["llm_recommendation"],
        response["confidence_score"],
        response["confidence_explanation"],
        response["requirements"],
        response["category_scores"],
        response["initial_resume_impression"],
        response["strengths"],
        response["concerns"],
        response["what_would_change"],
        response["screening_questions"],
        response["next_steps"],
    )

    score = job.analysis.match_score

    if score >= 85:
        job.analysis.hiring_decision = "Strong Yes"
    elif score >= 70:
        job.analysis.hiring_decision = "Yes"
    elif score >= 55:
        job.analysis.hiring_decision = "Maybe"
    elif score >= 40:
        job.analysis.hiring_decision = "No"
    else:
        job.analysis.hiring_decision = "Strong No"


def main():
    job_url = input("Enter the job URL: ").strip()
    parsed_url = urlparse(job_url)

    if (
        parsed_url.scheme != "https"
        or parsed_url.netloc not in {"linkedin.com", "www.linkedin.com"}
        or not parsed_url.path.startswith("/jobs/")
    ):
        raise ValueError("Invalid LinkedIn job URL")

    job = Job(job_url=job_url)

    with open("data/job.txt", encoding="utf-8") as file:
        metadata, description = preprocess_job(file.read())

        job.name = parse_job_name(metadata)
        job.company = parse_company(metadata)
        job.job_types = parse_job_type(metadata)
        job.location, job.date_posted, job.applicant_count = parse_metadata(metadata)
        job.min_salary, job.max_salary = parse_salary(metadata)
        job.pay_type = parse_pay_type(metadata)

        if "--ai" in sys.argv:
            logger.info("Performing AI analysis...")
            get_ai_analysis(job, description)

            # print(job)
            # print(job.analysis)

        page = send_to_notion(job)
        logger.info(f"Created Notion page: {page.get('url')}")


if __name__ == "__main__":
    try:
        load_dotenv()
        configure_logging()
        main()
    except APIResponseError as e:
        logger.error(f"Notion API error: {e}")
        sys.exit(1)
    except FileNotFoundError as e:
        logger.error(
            "Required file not found: %s",
            e.filename or e,
        )
        sys.exit(1)
    except JSONDecodeError as e:
        logger.error("Invalid JSON in candidate profile or model response: %s", e)
        sys.exit(1)
    except (RequestError, ResponseError, ConnectionError) as e:
        logger.error("Ollama request failed: %s", e)
        sys.exit(1)
    except ValueError as e:
        logger.error("%s", e)
        sys.exit(1)
    except Exception:
        logger.exception("Unexpected error while running application")
        sys.exit(1)
