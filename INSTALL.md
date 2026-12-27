# Installing VERRAL 1.2.5

## VERRAL 2.0.0 workspace usage

The existing installation procedure, Python requirements,
Nmap, TShark, and supported AI provider configuration remain
applicable to version 2.0.0.

After initialization:

1. Open VERRAL Workspace in Agent mode.
2. Configure your authorized assessment target and AI model.
3. For live capture, select an authorized endpoint in
   Blue Team > Live Capture.
4. Return to Agent mode and enter a supported instruction.
5. Review the returned evidence and generated reports.

Example:

    Scan 127.0.0.1:8000 and generate a report

For live capture and automatic reporting:

    Capture UDP traffic on port 8080 for 5 seconds and generate a report

Enter `Show agent commands` to view the available commands.

Raw packet evidence is retained locally. Conversation payload
previews are not included in automatic model requests or ordinary
conversation exports.



## Application startup

By default, VERRAL displays its Dashboard for five seconds before
opening VERRAL Workspace in Agent mode.

Interacting with the application during this interval cancels the
automatic transition. The Dashboard remains available from the sidebar.

To disable automatic navigation, open Settings, locate Application
Startup in the Appearance section, select Dashboard, and save your
settings. The preference takes effect on the next launch.

Existing configurations without this preference use VERRAL Workspace
by default. Entering Agent mode does not initiate an investigation.


## Requirements

- Parrot OS or a compatible Debian-based Linux environment
- Python 3.13
- Python virtual environment support
- Tkinter
- Nmap
- TShark
- Wireshark for graphical packet viewing
- Ollama with the qwen2.5:3b model for AI features

The verified v1.2.5 deployment uses a Linux virtual
machine and a Windows Ollama host.

## Python environment

From the VERRAL project directory:

    python3 -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements.txt
    python -m pip check

## Initialize configuration

    python initialize_verral.py

Initialization creates the default local configuration
and authorization registry without replacing existing
valid settings.

## Ollama connection

The verified v1.2.5 configuration expects Ollama at:

    http://192.168.56.1:11434

Use an isolated host-only network for this deployment.
Other deployment configurations require separate
validation.

## Launch VERRAL

    python -m gui.app

## Packet capture

Live capture requires appropriate operating-system
permissions and explicit authorization.

Do not run the entire application as root.

## Private information

Configuration, historical reports, activity logs,
packet captures, and backups must not be published
with the public source distribution.

## Creator

Chris Connell

## Installation verification

    python -m unittest discover -s tests -v


## Network environments

New installations start with localhost authorization.

Additional private network environments and individual
target profiles can be configured through the application.

Remote assessments require explicit authorization and
successful route verification.

Routed packet capture only observes authorized endpoint
traffic visible to the selected local interface.

If Ollama is unavailable, assessment evidence can still
be collected and retained without AI analysis.


## AI conversation storage

VERRAL maintains separate local conversation histories for Chat,
Agent and Tutor. Interrupted responses are retained.

Use Export in the AI workspace to save an individual conversation.
Keep exported conversations and SQLite databases private.


## AI models and hardware profiles

1. Install and start Ollama on your preferred trusted computer.
2. Use `ollama list` to review installed models.
3. Open VERRAL Settings and enter the local AI server endpoint.
4. Select or type the exact installed model name.
5. Choose a hardware profile and save the configuration.
6. Use Refresh Models to retrieve the available models.

Lightweight is recommended for CPU-only or memory-limited systems.
Balanced retains additional conversation context.
Performance uses a larger context window for higher-capacity systems.

Conversation history is preserved locally regardless of profile.
Do not expose the Ollama API to the public internet.
