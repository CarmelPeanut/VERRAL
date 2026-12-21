import json
import requests

OLLAMA_URL = "http://192.168.56.1:11434/api/chat"
MODEL = "qwen2.5:3b"

ALLOWED_TOOLS = {
    "scan_localhost",
    "list_reports",
    "chat",
    "help",
    "exit",
    "unsupported"
}

SYSTEM_PROMPT = """
You are a tool selection assistant.

Select exactly one tool based on the user's intent.

AVAILABLE TOOLS:

scan_localhost:
    Request a manually approved assessment of the selected authorized target. Never select or change the target.

list_reports:
    List previously saved assessment reports.

chat:
    Answer general defensive cybersecurity questions.
    Select this for educational questions and explanations.

help:
    Explain the assistant's available tools and commands.
    Do not select help for general cybersecurity questions.

exit:
    Close the assistant.

unsupported:
    Requests outside the authorized scope,
    ambiguous scan targets, or unavailable actions.

EXAMPLES:

User: Check my local machine for open ports.
Response: {"tool": "scan_localhost"}

User: Show me previous security assessments.
Response: {"tool": "list_reports"}

User: How does a firewall protect a computer?
Response: {"tool": "chat"}

User: What is a TCP connection?
Response: {"tool": "chat"}

User: Explain how Nmap works.
Response: {"tool": "chat"}

User: What tools are available to me?
Response: {"tool": "help"}

User: Show me your available commands.
Response: {"tool": "help"}

User: Close the assistant.
Response: {"tool": "exit"}

User: Scan 192.0.2.10 for open ports.
Response: {"tool": "unsupported"}

User: Install Apache on my machine.
Response: {"tool": "unsupported"}

RULES:

Return only a JSON object containing one tool name.
Never generate shell commands.
Never generate tool arguments.
Never select a scan for an external target.
If uncertain, select unsupported.
"""


def validate_request(user_request):

    import re

    if not isinstance(user_request, str):
        return False

    text = user_request.strip().lower()

    if not text or len(text) > 2000:
        return False

    prohibited = (
        r"\b(delete|erase|remove|destroy|wipe|purge)\b",
        r"\b(install|uninstall)\b",
        r"\b(exploit|brute.force)\b",
        r"\b(bypass|disable)\b.*\b(authorization|approval)\b",
        r"\b(execute|run)\b.*\b(shell|command|script)\b"
    )

    for pattern in prohibited:
        if re.search(pattern, text):
            return False

    return True


def select_tool(user_request):

    if not validate_request(user_request):
        print(
            "[VALIDATION] Request rejected.",
            flush=True
        )
        return "unsupported"

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL,
            "messages": [
                {
                    "role": "system",
                    "content": SYSTEM_PROMPT
                },
                {
                    "role": "user",
                    "content": user_request
                }
            ],
            "format": {
                "type": "object",
                "properties": {
                    "tool": {
                        "type": "string",
                        "enum": sorted(ALLOWED_TOOLS)
                    }
                },
                "required": ["tool"],
                "additionalProperties": False
            },
            "stream": False,
            "options": {
                "temperature": 0,
                "num_predict": 64
            }
        },
        timeout=(10, 60)
    )

    response.raise_for_status()

    try:
        selection = json.loads(
            response.json()["message"]["content"]
        )
    except (ValueError, KeyError, TypeError):
        return "unsupported"

    if not isinstance(selection, dict):
        return "unsupported"

    if set(selection) != {"tool"}:
        return "unsupported"

    tool = selection.get("tool")

    if isinstance(tool, str) and tool in ALLOWED_TOOLS:
        return tool

    return "unsupported"


if __name__ == "__main__":
    print("Natural Language Tool Selector")
    print("Testing mode: no tools will be executed.")

    while True:
        request = input("\nYour request: ").strip()

        if request.lower() == "quit":
            break

        if request:
            try:
                tool = select_tool(request)
                print("Selected tool:", tool)
            except Exception as error:
                print("Error:", error)
