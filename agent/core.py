import json

from config import client, MODEL
from agent.prompts import SYSTEM_PROMPT
from tools.schemas import TOOLS
from tools.registry import TOOL_REGISTRY


class StudyAgent:

    def __init__(self):
        self.messages = [
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            }
        ]


    def execute_tool(self, tool_call):

        name = tool_call.function.name

        function = TOOL_REGISTRY.get(name)

        if function is None:
            return "Error: Unknown tool."

        try:
            arguments = json.loads(
                tool_call.function.arguments
            )

            if not isinstance(arguments, dict):
                return "Error: Invalid arguments."

            if name == "read_powerpoint":

                filename = arguments.get("filename")
                slide_number = arguments.get("slide_number")

                if not isinstance(filename, str):
                    return "Error: Invalid filename."

                if type(slide_number) is not int or slide_number < 1:
                    return "Error: Invalid slide number."

            print(f"\n[Executing Tool]: {name}")


            result = function(**arguments)

            return json.dumps(
                result,
                ensure_ascii=False
            )

        except (ValueError, TypeError, OSError) as error:

            print("[Tool Error]", type(error).__name__)

            return "Error: Could not execute the tool."

    def chat(self, user_input: str) -> str:

        self.messages.append({
            "role": "user",
            "content": user_input
        })

        for _ in range(5):

            response = client.chat.completions.create(
                model=MODEL,
                messages=self.messages,
                tools=TOOLS,
                tool_choice="auto"
            )

            message = response.choices[0].message

            self.messages.append(message)

            if not message.tool_calls:
                return message.content or ""

            for tool_call in message.tool_calls:

                result = self.execute_tool(tool_call)

                self.messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": result
                })

        return "Tool execution limit reached."
