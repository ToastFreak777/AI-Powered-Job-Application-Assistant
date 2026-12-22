import re
import os

from urllib.parse import urlparse

from notion_client import Client
from notion_client.errors import APIResponseError

from src.job import Job

job_url = input("Enter the job URL: ").strip()
parsed_url = urlparse(job_url)

if (
    parsed_url.scheme != "https"
    or parsed_url.netloc not in {"linkedin.com", "www.linkedin.com"}
    or not parsed_url.path.startswith("/jobs/")
):
    raise ValueError("Invalid LinkedIn job URL")

job = Job(job_url=job_url)


def parse_job_name(text):
    if len(text) > 2 and text[0].startswith("Company logo for,"):
        return text[2].strip()

    return None


def parse_company(text):
    if len(text) > 1 and text[0].startswith("Company logo for,"):
        return text[1].strip()

    return None


def parse_job_type(text):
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


def parse_metadata(text):
    if len(text) <= 3 or not text[0].startswith("Company logo for,"):
        return None, None, None

    parts = [part.strip() for part in text[3].split("·")]

    location = (
        [part.strip() for part in parts[0].split(",") if part.strip()]
        if len(parts) > 0
        else []
    )

    date_posted = parts[1] if len(parts) > 1 else None
    applicant_count = parts[2] if len(parts) > 2 else None

    return location, date_posted, applicant_count


def parse_salary(text):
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


def parse_pay_type(text):
    for line in text:
        line = line.lower()

        if "/hr" in line or "/hour" in line:
            return "Hourly"

        if "/month" in line:
            return "Monthly"

        if "/yr" in line or "/year" in line:
            return "Salary"

    return None


def preprocess_job(text):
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
        raise ValueError("Could not isolate the main job header")

    return lines[start:end]


def send_to_notion(job):
    notion = Client(auth=os.environ["NOTION_API_TOKEN"])

    properties = {}

    if job.name:
        properties["Name"] = {"title": [{"text": {"content": job.name}}]}
    if job.company:
        properties["Company"] = {"select": {"name": job.company}}
    if job.job_types:
        properties["Job Type"] = {
            "multi_select": [{"name": jt} for jt in job.job_types]
        }
    if job.location:
        properties["Location"] = {
            "multi_select": [{"name": loc} for loc in job.location]
        }
    if job.date_posted:
        properties["Date Posted"] = {
            "rich_text": [{"text": {"content": job.date_posted}}]
        }
    if job.applicant_count:
        properties["Applicant Count"] = {
            "rich_text": [{"text": {"content": job.applicant_count}}]
        }
    if job.min_salary is not None:
        properties["Min. Salary"] = {"number": job.min_salary}
    if job.max_salary is not None:
        properties["Max. Salary"] = {"number": job.max_salary}
    if job.pay_type:
        properties["Pay Type"] = {"select": {"name": job.pay_type}}
    if job.ai_rating is not None:
        properties["Ai Rating"] = {"number": job.ai_rating}
    if job.job_url:
        properties["Job URL"] = {"url": job.job_url}
    if job.source:
        properties["From"] = {"select": {"name": job.source}}

    create_args = {
        "parent": {"database_id": os.environ["NOTION_DATABASE_ID"]},
        "properties": properties,
    }

    template_id = os.environ.get("NOTION_TEMPLATE_ID")

    if not template_id:
        raise ValueError("Template ID is required to create a Notion page.")

    create_args["template"] = {
        "type": "template_id",
        "template_id": template_id,
    }

    return notion.pages.create(**create_args)


try:
    with open("job.txt", encoding="utf-8") as file:
        text = file.read()
        text = preprocess_job(text)

        job.name = parse_job_name(text)
        job.company = parse_company(text)
        job.job_types = parse_job_type(text)
        job.location, job.date_posted, job.applicant_count = parse_metadata(text)
        job.min_salary, job.max_salary = parse_salary(text)
        job.pay_type = parse_pay_type(text)

        # for key, value in job.items():
        #     if value is None:
        #         print(f"Warning: {key} is None")
        #     print(f"{key}: {value}")

        page = send_to_notion(job)
        # print("Created Notion page:", page)
        print("Created Notion page:", page.get("url"))

    # with open("job.json", "w", encoding="utf-8") as file:
    #     json.dump(job, file, indent=4)


except APIResponseError as e:
    print(f"Notion API error: {e}")
except FileNotFoundError:
    print("The file job.txt was not found.")
