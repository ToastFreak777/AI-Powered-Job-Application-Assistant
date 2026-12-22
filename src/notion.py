import os

from notion_client import Client

from src.job import Job


def send_to_notion(job: Job) -> dict:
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
