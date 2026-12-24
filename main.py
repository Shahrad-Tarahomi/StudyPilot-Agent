from agent.core import StudyAgent


def main():

    agent = StudyAgent()

    print("StudyPilot AI is ready!")
    print("Type 'exit' to quit.\n")

    while True:

        user_input = input("You: ").strip()

        if user_input.lower() == "exit":
            break

        if not user_input:
            continue

        answer = agent.chat(user_input)

        print(f"\nStudyPilot: {answer}\n")


if __name__ == "__main__":
    main()
