import json
import urllib.request
import subprocess
from pathlib import Path
from model_adapter import GenieXAdapter
from datetime import datetime
from zoneinfo import ZoneInfo

from tools import TOOLS


models_url = "http://127.0.0.1:18181/v1/models"

with urllib.request.urlopen(models_url, timeout=10) as response:
    result = json.load(response)

models = [model["id"] for model in result["data"]]

print("\n=== DESK SECRETARY ===")
print("\nAvailable AI Models:\n")

for index, model in enumerate(models, start=1):
    display_name = model

    if model == "qualcomm/Qwen3-VL-4B-Instruct:W4A16":
        display_name += " (Recommended)"
    print(f"{index}. {display_name}")


choice = int(input("\nSelect a model number: "))

if choice < 1 or choice > len(models):
    raise SystemExit("Invalid model selection.")

selected_model = models[choice - 1]

ai = GenieXAdapter(selected_model)

prompt_file = Path(__file__).resolve().parent / "system_prompt.txt"

system_prompt = prompt_file.read_text(encoding="utf-8")


print("\nSelected:", selected_model)
print("Type '/exit' to quit.")
print("Type '/tools' to see the tools available to the model.")
print("Type '/system' to edit the system prompt. (Advanced)")


while True:
    user_input = input("\nYou: ").strip()

    if user_input.lower() == "/exit":
        break

    if user_input == "/system":
        subprocess.run(["nano", str(prompt_file)], check=True)
        system_prompt = prompt_file.read_text(encoding="utf-8")
        print("System prompt updated.")
        continue

    if user_input == "/tools":
        print("\nAvailable Tools:")
        for name in TOOLS:
            print("-", name)
        continue

    now = datetime.now(ZoneInfo("America/Los_Angeles"))

    routing_instructions = (
        system_prompt
        + "\nCurrent Pacific date and time: "
        + now.isoformat()
        + "\nYou have access to these tools: "
        + ", ".join(TOOLS.keys())
        + "\nReturn ONLY a JSON object."
        + "\nFor calendar creation, use this format:"
        + '\n{"tool":"create_outlook_event",'
        + '"arguments":{"title":"Meeting",'
        + '"date":"2026-12-04","time":"15:00"}}'
        + "\nUse YYYY-MM-DD for dates and HH:MM for 24-hour times."
        + "\nResolve relative dates using the current date."
        + "\nIf required details are missing, ask a question instead."
        + '\nFor ordinary conversation or questions, return:'
        + '\n{"tool":"none","answer":"Your response here"}'
        + "\nNever claim a tool succeeded before execution."
    )

    try:
        raw = ai.generate(user_input, routing_instructions)
        raw = raw.strip()

        if raw.startswith("```"):
            raw = raw.split("\n", 1)[1]
            raw = raw.rsplit("```", 1)[0].strip()

        action = json.loads(raw)
        tool = action.get("tool")

        if tool == "none":
            print("\nDesk Secretary:", action["answer"])
            continue

        if tool not in TOOLS:
            print("Unknown tool requested:", tool)
            continue

        arguments = action["arguments"]

        print("\nProposed action:", tool)
        print(json.dumps(arguments, indent=2))

        if tool == "create_outlook_event":
            print("Duration: 60 minutes (default)")
            print("Timezone: Pacific")

        confirmation = input("Execute this action? (y/n): ")

        if confirmation.strip().lower() != "y":
            print("Action cancelled.")
            continue

        result = TOOLS[tool](arguments)

        print("\nOutlook confirmed the event was created!")
        print("Title:", result["subject"])
        print("Event ID:", result["id"])

    except (ValueError, KeyError, TypeError) as error:
        print("Invalid model response or arguments:", error)

    except Exception as error:
        print("Request failed:", error)
