from config.app_info import APP_NAME, CREATOR, application_title
import sys
import requests
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from agent.assessment_runner import run_assessment

OLLAMA_URL = "http://192.168.56.1:11434/api/chat"
MODEL = "qwen2.5:3b"

REPORT_DIR = Path(__file__).resolve().parents[1] / "reports"


def show_help():
    print("""
Available commands:

  scan     Request an approved single-target assessment
  reports  List saved assessment reports
  chat     Ask a cybersecurity question
  help     Display available commands
  exit     Close the assistant
""")


def run_scan():
    """Run a manually approved assessment."""
    return run_assessment()


def list_reports():
    reports = sorted(REPORT_DIR.glob("assessment_*"))

    if not reports:
        print("No assessment reports found.")
        return

    print("\nSaved assessment reports:")

    for report in reports:
        print(f"  {report.name}")


def chat():
    question = input("Your question: ").strip()

    if not question:
        return

    print("Waiting for Qwen...\n")

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL,
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "You are a defensive cybersecurity "
                        "assistant. Provide accurate educational "
                        "information. Do not invent facts. "
                        "Authorized testing is restricted to "
                        "the selected authorized target. You cannot execute commands."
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


def main():
    print("=" * 50)
    print(application_title())
    print(f"Created by {CREATOR}")
    print("Model: Qwen 2.5 3B")
    print("Assessment target: selected in Settings")
    print("=" * 50)

    show_help()

    while True:
        try:
            command = input("\nAI-Pentester > ").strip().lower()

            if command == "scan":
                run_scan()

            elif command == "reports":
                list_reports()

            elif command == "chat":
                chat()

            elif command == "help":
                show_help()

            elif command == "exit":
                print("Closing assistant.")
                break

            elif command:
                print("Unknown command. Type help.")

        except (KeyboardInterrupt, EOFError):
            print("\nClosing assistant.")
            break

        except Exception as error:
            print(f"Error: {error}")


if __name__ == "__main__":
    main()
