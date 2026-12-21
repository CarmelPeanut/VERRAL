import sys
import requests
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from agent.tool_selector import select_tool
from agent.interactive import run_scan, list_reports

OLLAMA_URL = "http://192.168.56.1:11434/api/chat"
MODEL = "qwen2.5:3b"


def answer_question(question):
    print("Waiting for Qwen...\n")

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL,
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "You are a defensive cybersecurity assistant. "
                        "Provide accurate educational information. "
                        "Distinguish facts from assumptions. "
                        "You cannot execute terminal commands. "
                        "Testing requires an explicitly authorized selected target."
                    )
                },
                {
                    "role": "user",
                    "content": question
                }
            ],
            "stream": False,
            "options": {
                "temperature": 0.1
            }
        },
        timeout=300
    )

    response.raise_for_status()
    print(response.json()["message"]["content"])


def show_capabilities():
    print("""
Available capabilities:

- Assess the selected authorized target for open TCP ports.
- Analyze scan results using Qwen.
- Generate security assessment reports.
- List previously saved reports.
- Answer defensive cybersecurity questions.
- Close the assistant.

Assessment target: selected in Settings
Scanning requires user approval.
""")


def execute_tool(tool, user_request):
    if tool == "scan_localhost":
        # Authorization is handled by the shared runner.
        run_scan()

    elif tool == "list_reports":
        list_reports()

    elif tool == "chat":
        answer_question(user_request)

    elif tool == "help":
        show_capabilities()

    elif tool == "exit":
        print("Closing assistant.")
        return False

    else:
        print("Request unsupported or outside authorized scope.")

    return True


def main():
    print("=" * 50)
    print("AUTONOMOUS AI PENTESTING ASSISTANT")
    print("Model: Qwen 2.5 3B")
    print("Assessment target: selected in Settings")
    print("Mode: Supervised tool execution")
    print("=" * 50)

    show_capabilities()

    while True:
        try:
            request = input("\nAI-Pentester > ").strip()

            if not request:
                continue

            if request.lower() in {"exit", "quit"}:
                print("Closing assistant.")
                break

            print("Determining appropriate tool...")

            tool = select_tool(request)

            print("Selected tool:", tool)

            if not execute_tool(tool, request):
                break

        except (KeyboardInterrupt, EOFError):
            print("\nClosing assistant.")
            break

        except Exception as error:
            print(f"Error: {error}")


if __name__ == "__main__":
    main()
