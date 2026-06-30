from agent.agent import ResearchAssistantAgent


def main():
    print("\nCompany Research Assistant Agent")
    print("Type 'exit' or 'quit' to stop.\n")

    agent = ResearchAssistantAgent()

    while True:
        question = input("You: ").strip()

        if not question:
            continue

        if question.lower() in {"exit", "quit"}:
            print("Goodbye.")
            break

        answer = agent.chat(question)

        print("\nAssistant:")
        print(answer)
        print()


if __name__ == "__main__":
    main()