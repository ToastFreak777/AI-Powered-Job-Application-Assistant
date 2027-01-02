import json
import logging
import sys

from ollama import RequestError, ResponseError

from src.logger import configure_logging

logger = logging.getLogger(__name__)

# from src.llm import LocalLLM

# def talk_to_LLM():
#     llm = LocalLLM()

#     print(f"Using model: {llm.model}")
#     print("Type 'exit' to quit.\n")

#     while True:
#         prompt = input("You: ")

#         if prompt.lower() in ("exit", "quit"):
#             break

#         try:
#             response = llm.chat(prompt)

#             if llm.options.get("stream", False):
#                 print("AI: ", end="", flush=True)

#                 for chunk in response:
#                     content = chunk.message.content

#                     if content:
#                         print(content, end="", flush=True)

#                 print()
#             else:
#                 print(f"\nAI: {response}\n")

#         except Exception as error:
#             print(f"Error: {error}")


if __name__ == "__main__":
    try:
        configure_logging()

        from src.candidate import (
            extract_resume_text,
            generate_candidate_profile,
            validate_candidate_profile,
        )

        resume_text = extract_resume_text("data/resume.pdf")

        with open("data/resume.txt", "w", encoding="utf-8") as file:
            file.write(resume_text)

        profile = generate_candidate_profile(resume_text)

        validate_candidate_profile(profile)

        with open("data/candidate_profile.json", "w", encoding="utf-8") as file:
            json.dump(profile, file, indent=4, ensure_ascii=False)
    except FileNotFoundError as e:
        logger.error(
            "Required file not found: %s",
            e.filename or e,
        )
        sys.exit(1)
    except json.JSONDecodeError as e:
        logger.error("Model returned invalid candidate-profile JSON: %s", e)
        sys.exit(1)
    except (RequestError, ResponseError, ConnectionError) as e:
        logger.error("Ollama request failed: %s", e)
        sys.exit(1)
    except ValueError as e:
        logger.error("%s", e)
        sys.exit(1)
    except Exception:
        logger.exception("Unexpected error while generating candidate profile")
        sys.exit(1)
