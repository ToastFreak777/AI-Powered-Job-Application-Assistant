from src.llm import LocalLLM


def main():
    llm = LocalLLM()

    print(f"Using model: {llm.model}")
    print("Type 'exit' to quit.\n")

    while True:
        prompt = input("You: ")

        if prompt.lower() in ("exit", "quit"):
            break

        try:
            response = llm.chat(prompt)

            if llm.options.get("stream", False):
                print("AI: ", end="", flush=True)

                for chunk in response:
                    print(chunk.message.content, end="", flush=True)

                print()
            else:
                print(f"\nAI: {response}\n")

        except Exception as error:
            print(f"Error: {error}")


if __name__ == "__main__":
    main()
