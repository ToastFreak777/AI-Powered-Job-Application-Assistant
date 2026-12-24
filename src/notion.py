import os

from notion_client import Client

from src.job import Job


def send_to_notion(job: Job) -> dict:
    notion = Client(auth=os.environ["NOTION_API_TOKEN"])

    properties = build_properties(job)

    template_id = os.environ.get("NOTION_TEMPLATE_ID")

    if not template_id:
        raise ValueError("Template ID is required to create a Notion page.")

    print(f"Creating Notion page with properties: {properties}")

    # Create Notion Page first because you can't use a template & have page content at the same time (Notion API limitation)
    page = notion.pages.create(
        parent={"database_id": os.environ["NOTION_DATABASE_ID"]},
        properties=properties,
        template={"type": "template_id", "template_id": template_id},
    )

    # Add the page content to the created page
    children = build_page_content(job)

    if children:
        notion.blocks.children.append(block_id=page["id"], children=children)

    return page


def build_page_content(job: Job) -> list[dict]:
    children = []

    if not job.analysis:
        return children

    analysis = job.analysis

    def heading(text: str, level: int = 2) -> dict:
        block_type = f"heading_{level}"
        return {
            "object": "block",
            "type": block_type,
            block_type: {"rich_text": [{"type": "text", "text": {"content": text}}]},
        }

    def paragraph(text: str | None) -> dict | None:
        if not text:
            return None

        return {
            "object": "block",
            "type": "paragraph",
            "paragraph": {
                "rich_text": [{"type": "text", "text": {"content": str(text)}}]
            },
        }

    def bullet(text: str) -> dict:
        return {
            "object": "block",
            "type": "bulleted_list_item",
            "bulleted_list_item": {
                "rich_text": [{"type": "text", "text": {"content": str(text)}}]
            },
        }

    def numbered_item(text: str) -> dict:
        return {
            "object": "block",
            "type": "numbered_list_item",
            "numbered_list_item": {
                "rich_text": [{"type": "text", "text": {"content": str(text)}}]
            },
        }

    def add_paragraph(text: str | None):
        block = paragraph(text)
        if block:
            children.append(block)

    def add_list(title: str, items: list[str], numbered: bool = False):
        if not items:
            return

        children.append(heading(title, 3))
        children.append(divider())
        create_item = numbered_item if numbered else bullet

        for item in items:
            children.append(create_item(item))

    def divider() -> dict:
        return {
            "object": "block",
            "type": "divider",
            "divider": {},
        }

    # --------------------------------------------------
    # AI Assessment
    # --------------------------------------------------

    children.append(heading("AI Assessment"))
    children.append(divider())

    add_paragraph(analysis.initial_resume_impression)

    metadata = []

    if analysis.model:
        metadata.append(f"Model: {analysis.model}")

    if analysis.match_score is not None:
        metadata.append(f"Match Score: {analysis.match_score}/100")

    if analysis.hiring_decision:
        metadata.append(f"Hiring Decision: {analysis.hiring_decision}")

    if analysis.llm_recommendation:
        metadata.append(f"LLM Recommendation: {analysis.llm_recommendation}")

    if analysis.confidence_score is not None:
        metadata.append(f"Confidence: {analysis.confidence_score}/100")

    if metadata:
        add_paragraph(" | ".join(metadata))

    children.append(heading("Confidence Explanation", 3))
    children.append(divider())

    add_paragraph(analysis.confidence_explanation)

    # --------------------------------------------------
    # Category Scores
    # --------------------------------------------------

    if analysis.category_scores:
        children.append(heading("Category Scores"))
        children.append(divider())

        rows = [
            {
                "object": "block",
                "type": "table_row",
                "table_row": {
                    "cells": [
                        [{"type": "text", "text": {"content": "Category"}}],
                        [{"type": "text", "text": {"content": "Score"}}],
                    ]
                },
            }
        ]

        for category, score in analysis.category_scores.items():
            rows.append(
                {
                    "object": "block",
                    "type": "table_row",
                    "table_row": {
                        "cells": [
                            [
                                {
                                    "type": "text",
                                    "text": {
                                        "content": category.replace("_", " ").title()
                                    },
                                }
                            ],
                            [{"type": "text", "text": {"content": str(score)}}],
                        ]
                    },
                }
            )

        children.append(
            {
                "object": "block",
                "type": "table",
                "table": {
                    "table_width": 2,
                    "has_column_header": True,
                    "has_row_header": False,
                    "children": rows,
                },
            }
        )

    # --------------------------------------------------
    # Requirements Analysis
    # --------------------------------------------------

    if analysis.requirements:
        children.append(heading("Requirements Analysis"))
        children.append(divider())

        for requirement in analysis.requirements:
            name = requirement.get("requirement", "Unnamed requirement")
            status = requirement.get("status", "Unknown")
            evidence = requirement.get("evidence")

            text = f"{name} — {status}"

            if evidence:
                text += f"\nEvidence: {evidence}"

            children.append(bullet(text))

    # --------------------------------------------------
    # Strengths and Concerns
    # --------------------------------------------------

    add_list("Strengths", analysis.strengths)
    add_list("Concerns", analysis.concerns)

    # --------------------------------------------------
    # What Would Change the Assessment?
    # --------------------------------------------------

    add_list("What Would Change the Assessment", analysis.what_would_change)

    # --------------------------------------------------
    # Screening Questions
    # --------------------------------------------------

    add_list(
        "Screening Questions",
        analysis.screening_questions,
        numbered=True,
    )

    # --------------------------------------------------
    # Next Steps
    # --------------------------------------------------

    add_list("Next Steps", analysis.next_steps)

    return children


def build_properties(job: Job) -> dict:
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
    if job.analysis is not None:
        properties["Match Score"] = {"number": job.analysis.match_score}
    if job.job_url:
        properties["Job URL"] = {"url": job.job_url}
    if job.source:
        properties["Source"] = {"select": {"name": job.source}}

    return properties
