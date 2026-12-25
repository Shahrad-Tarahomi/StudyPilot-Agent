from agent.core import StudyAgent
from agent.api_errors import error_message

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

        try:

            answer = agent.chat(user_input)

            print(f"\nStudyPilot: {answer}\n")

        except Exception as error:

            print(
                f"\nError: {error_message(error)}\n"
            )

            print(
                f"[DEBUG] {type(error).__name__}"
            )


if __name__ == "__main__":
    main()
