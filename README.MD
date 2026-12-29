# AI-Powered Job Application Assistant

An AI-powered job application management tool that analyzes resumes, evaluates job opportunities, and assesses candidate-job compatibility using locally hosted large language models.

## Overview

Previously, I was manually applying to jobs, entering application details into my Notion database, and copying job descriptions into LLMs to generate AI-powered analyses.

I built this project to automate that entire workflow and eliminate repetitive manual work. Now, I can simply apply for a job, enter the job information into the script, and let the program handle the rest—from organizing application details in Notion to generating AI-powered job analyses.

The goal was to streamline my job search, save time, and make the application tracking process more efficient.

The application automates several stages of the job application workflow:

- Extracts structured candidate information from resumes.
- Parses job descriptions and extracts relevant job information from linkedin.
- Evaluates candidate qualifications against job requirements.
- Generates AI-powered compatibility scores and hiring assessments.
- Organizes job opportunities and evaluation results in Notion.

The project uses locally hosted LLMs through Ollama, allowing AI-powered analysis without relying on external AI APIs.

LinkedIn pages are processed through a manual clipboard workflow instead of automated scraping. This avoids sending automated browser requests to LinkedIn and reduces the risk of rate limits or account restrictions. Local parsing currently depends on LinkedIn’s copied text structure, so UI changes may require parser updates.

## Features

- **Resume Analysis:** Extracts education, experience, technical skills, projects, and qualifications from PDF resumes.
- **Job Description Parsing:** Extracts job details, requirements, qualifications, and employment information.
- **Candidate Evaluation:** Compares candidate qualifications against job requirements.
- **Compatibility Scoring:** Calculates weighted match scores based on required qualifications, technical alignment, relevant experience, and preferred qualifications.
- **AI Recommendations:** Generates hiring recommendations, confidence assessments, strengths, concerns, and suggested next steps.
- **Notion Integration:** Automatically creates organized Notion database entries containing job information and AI-generated assessments.
- **Local LLM Processing:** Uses Ollama to run language models locally.

## Tech Stack

| Category        | Technologies                |
| --------------- | --------------------------- |
| Language        | Python                      |
| AI / LLM        | Ollama, Qwen, NuExtract     |
| Data Extraction | PyMuPDF                     |
| Data Validation | In Progress                 |
| Integrations    | Notion API                  |
| Configuration   | YAML, Environment Variables |
| Version Control | Git                         |

## Architecture

The application consists of two main parts: candidate profile generation and job application processing.

First, `generate_data.py` extracts relevant information from the candidate's resume (PDF)
and generates a structured candidate_profile.json file.

The main program reads this profile alongside job.txt which contains the job description.
Depending on whether AI evaluation is enabled, the program either sends the candidate and job information directly
to Notion or passes them to a local LLM first to generate an AI-powered match assessment.

Finally, the job details and any generated AI analysis are sent to the Notion database for tracking and organization.

```text
       Resume PDF
           |
           v
    generate_data.py
           |
           v
   candidate_profile.json
           |
           +
   LinkedIn Job Description
           |
           v
        job.txt
           |
           +----------+
                      |
                      v
               Main Program
                      |
              +-------+-------+
              |               |
          AI Enabled?      AI Disabled
              |               |
              v               |
        Local LLM             |
              |               |
              v               |
       Match Assessment       |
              |               |
              +-------+-------+
                      |
                      v
             Notion Integration
                      |
                      v
               Notion Database
```

## Project Structure

```text
project/
├── config/
│   ├── config.yaml
├── data/
│   ├── candidate_profile.json
│   ├── resume.pdf
│   ├── resume.txt
│   └── job.txt
├── samples/
│   ├── profile.json
│   ├── notion.png
│   └── linkedin.txt
├── src/
│   ├── candidate.py
│   ├── config.py
│   ├── job.py
│   ├── llm.py
│   └── notion.py
├── .env
├── .env.example
├── .gitignore
├── README.MD
├── run_job.ps1
├── generate_data.py
├── main.py
└── requirements.txt
```

## Getting Started

### Prerequisites

- Python
- [Ollama](https://ollama.com/)
- Notion account and integration
- Git

### Installation

1. Clone the repository.

   ```bash
   git clone https://github.com/ToastFreak777/AI-Powered-Job-Application-Assistant.git
   cd AI-Powered-Job-Application-Assistant
   ```

2. Create and activate a virtual environment.

   **Windows (PowerShell):**

   ```powershell
     python -m venv .venv
     .\.venv\Scripts\Activate.ps1
   ```

3. Install dependencies.

   ```bash
   pip install -r requirements.txt
   ```

4. Configure Ollama and download the required models.

   ```bash
   ollama pull numind/nuextract3:Q6_K
   ```

   ```bash
   ollama pull qwen3.5:9b
   ```

5. Configure environment variables.

   Create a `.env` file in the project root:

   ```env
   NOTION_API_TOKEN=your_notion_api_token
   NOTION_DATABASE_ID=your_notion_database_id
   NOTION_TEMPLATE_ID=your_notion_template_id
   ```

6. Configure application settings.

   Update the YAML configuration files in the `config/` directory as needed.

7. Create the data folder

   Create a `data/` folder since the `generate_data` expects it.

### Notion Setup

1. Create a Notion integration.
2. Grant the integration access to your target database.
3. Configure the required database properties.
4. Add your integration credentials to `.env`.

For the database you will need these properties.

| Property Name   | Type             | Required |
| --------------- | ---------------- | -------- |
| Name            | Title            | Default  |
| Company         | Select           | Yes      |
| Job Type        | Multi-Select     | Yes      |
| Location        | Multi-Select     | Yes      |
| Min. Salary     | Number           | No       |
| Max. Salary     | Number           | No       |
| Pay Type        | Select           | No       |
| Status          | Status           | No       |
| Match Score     | Number           | No       |
| Date Posted     | Text             | No       |
| Applicant Count | Text             | No       |
| Job URL         | URL              | Yes      |
| Created         | Created time     | Default  |
| Edited          | Last edited time | Default  |
| Source          | Select           | Yes      |
| History         | Multi-Select     | No       |

## Usage

Currently this is a manual clipboard workflow

1. place resume (PDF) in the data/ folder
2. run `generate_data.py`
3. Copy Linkedin page text (Ctrl + A)
4. Run `run_job.ps1`
5. Provide the job URL when prompted.
6. View/Review AI generated response in notion.

**Run the application from project ROOT:**

generate_data

```bash
python generate_data.py
```

Main App with powershell script

```powershell
.\run_job.ps1
```

OR

```powershell
.\run_job.ps1 -AI
```

Main App without powershell

**IMPORTANT** you must manually paste the job page into data/job.txt for the app the work

```bash
python main.py
```

OR

```bash
python main.py --ai
```

The current program uses a notion template so to get it to work
you have to comment it out or create a template in notion.

In the notion.py file comment out these lines

```python
    # template_id = os.environ.get("NOTION_TEMPLATE_ID")

   #  if not template_id:
   #      raise ValueError("Template ID is required to create a Notion page.")

    # Create Notion Page first because you can't use a template & have page content at the same time (Notion API limitation)
    page = notion.pages.create(
        parent={"database_id": os.environ["NOTION_DATABASE_ID"]},
        properties=properties,
      #   template={"type": "template_id", "template_id": template_id},
    )
```

## Example Run

These sanitized examples show the inputs and an example Notion result.

| Sample                                    | What it shows                                 |
| ----------------------------------------- | --------------------------------------------- |
| [LinkedIn job text](samples/linkedin.txt) | Example clipboard input                       |
| [Candidate profile](samples/profile.json) | Structured resume data used for AI evaluation |
| [Notion result](samples/notion.png)       | Example page created by the app               |

### Example Notion result

![Example Notion page created by the application](samples/notion.png)

## AI Evaluation

The application evaluates candidate-job compatibility using weighted scoring categories.

| Evaluation Category      |   Weight |
| ------------------------ | -------: |
| Required Qualifications  |      40% |
| Technical Alignment      |      25% |
| Relevant Experience      |      25% |
| Preferred Qualifications |      10% |
| **Total**                | **100%** |

The evaluation produces:

- Overall compatibility score.
- Individual category scores.
- Requirement-by-requirement assessments.
- Hiring recommendation.
- Confidence score and explanation.
- Candidate strengths and potential concerns.
- Suggested screening questions and next steps.

## Configuration

Application configuration is managed through YAML files and environment variables.

| Configuration | Description                            |
| ------------- | -------------------------------------- |
| `config.yaml` | Application settings                   |
| `.env`        | API credentials and sensitive settings |

Never commit API tokens, credentials, or personal resume information.

## Data & Privacy

- The resume PDF is read locally. Extracted text and the generated candidate profile are stored in `data/`, which is excluded from Git.
- When AI evaluation is enabled, the candidate profile and job description are sent to the Ollama server configured in `config/config.yaml`. The default URL is `http://localhost:11434`; changing it to a remote server means candidate data is sent there.
- The copied job text is saved as `data/job.txt`.
- Job details and the generated assessment are sent to Notion. The original resume PDF is not uploaded, but the assessment may contain information derived from the candidate profile.
- Keep `.env` and personal files private, and review the generated assessment before sending it to Notion.

## Limitations

- AI-generated evaluations may contain inaccuracies or unsupported assumptions.
- Compatibility scores are estimates, not guarantees of hiring outcomes.
- Local LLM performance depends on the selected model and available hardware.
- Job description extraction depends on the content provided.
- AI recommendations should be treated as decision-support information, not definitive hiring decisions.
- LinkedIn Dependency: Job description parsing currently relies on the text copied from LinkedIn's job posting page. Changes to LinkedIn's UI or clipboard formatting may affect extraction and break parsing functionality.

## Future Improvements

- [ ] Retry or fallbacks if ai evaluation fails
- [x] CLI args to skip ai evaluation
- [ ] scrapper for parsing pages
- [ ] Error handling (beyond just exit program)
- [ ] If field is missing ask ai if its in the description e.g. salary
- [ ] Logging
- [ ] validation
- [ ] tests

## Acknowledgments

- [Ollama](https://ollama.com/)
- [Notion API](https://developers.notion.com/)
