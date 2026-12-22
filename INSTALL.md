# Installing VERRAL 1.1.1

## Requirements

- Parrot OS or a compatible Debian-based Linux environment
- Python 3.13
- Python virtual environment support
- Tkinter
- Nmap
- TShark
- Wireshark for graphical packet viewing
- Ollama with the qwen2.5:3b model

The verified V1.0 deployment uses a Linux virtual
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

The verified V1.0 configuration expects Ollama at:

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
