
import requests

OLLAMA_URL = "http://192.168.56.1:11434/api/chat"

payload = {
    "model": "qwen2.5:3b",
    "messages": [
        {
            "role": "system",
            "content": "You are an AI cybersecurity analyst. "
                       "Explain technical concepts clearly."
        },
        {
            "role": "user",
            "content": "Explain how Nmap identifies open ports."
        }
    ],
    "stream": False
}

try:
    response = requests.post(
        OLLAMA_URL,
        json=payload,
        timeout=120
    )

    response.raise_for_status()

    result = response.json()
    print("\nAI RESPONSE:\n")
    print(result["message"]["content"])

except requests.RequestException as error:
    print("Connection error:", error)
