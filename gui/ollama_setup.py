"""User-facing Ollama connection instructions."""


def build_setup_text(settings=None):
    settings = settings or {}
    ai = settings.get("ai", {})

    endpoint = ai.get("endpoint", "Unavailable")
    model = ai.get("model", "Unavailable")

    return f"""AI SETUP GUIDE

OLLAMA CONNECTION GUIDE

Why Ollama is required
----------------------
VERRAL uses Ollama as its local AI engine.
Ollama must be running and have the selected
AI model installed for AI features to work.

CURRENT VERRAL CONFIGURATION

Provider: {ai.get("provider", "Unavailable")}
Server: {endpoint}
Model: {model}

Connection status: Not tested.

1. INSTALL OLLAMA

Download Ollama from:
https://ollama.com/download

Install it on the computer that will run the AI model.

2. START OLLAMA

On Windows, open Ollama from the Start menu.

On Linux, if the server is not already running:
    ollama serve

Check installed models:
    ollama list

For VERRAL's standard lightweight model:
    ollama pull qwen2.5:3b

Only download the model if it is not already installed.

3. OLLAMA ON THE SAME COMPUTER

A typical local server endpoint is:
    http://127.0.0.1:11434

4. OLLAMA ON A WINDOWS HOST WITH A LINUX VM

Use the Windows host's private host-only adapter address.

Example:
    192.168.56.1

Quit the Windows Ollama application.
Open Windows user environment variable settings.

Set the user variable:

    OLLAMA_HOST = 192.168.56.1:11434

Restart Ollama from the Start menu.

Use your actual host-only adapter address if different.
Keep access limited to the trusted private VM connection.
Do not expose the Ollama API to the public internet.

From the Linux VM, verify the example connection:

    curl --max-time 5 http://192.168.56.1:11434/api/tags

The returned model list indicates that the server is
reachable. Confirm the required model appears in the list.

5. CONFIGURE VERRAL

Open Settings, then General and AI Configuration.

PROVIDER
The AI service that runs your models. Ollama is
currently the supported provider.

SERVER ENDPOINT
The address of the computer running the AI service.

AI MODEL
The exact name of the installed AI model.

INSTALLING AND SELECTING ADDITIONAL MODELS

On the computer running Ollama, open its terminal
or Windows PowerShell.

List models:
    ollama list

Download another model:
    ollama pull MODEL_NAME

Replace MODEL_NAME with the exact model you want
to install.

Return to VERRAL:
1. Open Settings and AI Configuration.
2. Click Refresh Models.
3. Select an installed model from the dropdown.

You may also type the exact model name directly
into the editable dropdown field.

4. Save the configuration.
5. Open VERRAL Workspace and ask a test question.

Refreshing models does not download models or
generate AI responses. VERRAL does not automatically
change the selected model.

The endpoint must identify the computer running Ollama,
not necessarily the target of your security investigation.

Enter the local or private-network server URL
in AI Configuration.

Save the server endpoint before refreshing models.
Select or type the required model and save again.

Public cloud endpoints are not supported by this
local Ollama configuration.

6. TROUBLESHOOTING

Connection refused:
    Confirm Ollama is running at the configured endpoint.

Connection timeout:
    Check the private network connection and narrow
    firewall permissions.

Model not found:
    Check the exact model name using ollama list.

Slow responses:
    A smaller local model may reduce memory and CPU usage.

7. CHOOSING A MODEL

Smaller models generally require less CPU time
and memory. They are suitable for lightweight
laptops and virtual-machine environments.

Larger models may offer stronger reasoning but
require additional computing resources.

Select a model appropriate for the computer
hosting Ollama, rather than the computer running
the VERRAL interface.


HARDWARE PROFILE OPTIONS

Lightweight:
    Recommended for CPU-only systems and limited memory.

Balanced:
    Retains more recent conversation context.

Performance:
    Larger context window for higher-capacity hardware.

Select a profile in Settings and save the configuration.
Token limits can also be adjusted individually.

Choose a profile based on the computer running the AI model.
All three profiles preserve the full conversation locally.
Only the context submitted to the model is adjusted.

Official documentation:
https://docs.ollama.com/quickstart
https://docs.ollama.com/faq
"""


def open_ollama_setup(window):
    import customtkinter as ctk

    from config.settings_manager import load_settings_strict

    existing = getattr(window, "_ollama_setup_window", None)

    if existing is not None and existing.winfo_exists():
        existing.lift()
        existing.focus_set()
        return

    try:
        settings = load_settings_strict()
    except (OSError, ValueError):
        settings = {}

    top = ctk.CTkToplevel(window)
    window._ollama_setup_window = top

    top.title("VERRAL - AI Setup")
    top.geometry("760x600")
    top.minsize(550, 400)
    top.transient(window)

    ctk.CTkLabel(
        top,
        text="Connect Your Local AI Engine",
        font=("Arial", 22, "bold")
    ).pack(anchor="w", padx=20, pady=15)

    text = ctk.CTkTextbox(
        top,
        wrap="word",
        font=("Arial", 13)
    )

    text.pack(
        fill="both", expand=True, padx=20, pady=5
    )

    text.insert("1.0", build_setup_text(settings))
    text.configure(state="disabled")

    ctk.CTkButton(
        top,
        text="Close",
        command=top.destroy
    ).pack(pady=15)

    top.focus_set()
