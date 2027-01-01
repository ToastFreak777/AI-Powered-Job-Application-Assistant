import json

from src.candidate import (
    extract_resume_text,
    generate_candidate_profile,
    validate_candidate_profile,
)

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
    resume_text = extract_resume_text("data/resume.pdf")

    with open("data/resume.txt", "w", encoding="utf-8") as file:
        file.write(resume_text)

    profile = generate_candidate_profile(resume_text)

    validate_candidate_profile(profile)

    with open("data/candidate_profile.json", "w", encoding="utf-8") as file:
        json.dump(profile, file, indent=4, ensure_ascii=False)
