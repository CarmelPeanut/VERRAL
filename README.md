# VERRAL

**Verifiable Evidence Review, Reporting and Audit Logs**

**Locally hosted AI-assisted Purple Team security assessment framework**

Version: 1.0.0
Creator: Chris Connell

## Overview

VERRAL combines supervised security assessments,
network traffic analysis, and evidence correlation
within a locally hosted graphical application.

The project emphasizes accountability, evidence
integrity, explicit authorization, and human oversight.

## Features

### Red Team

- Supervised Nmap security assessments
- Local AI-assisted interpretation
- Individual assessment approval
- Structured security reports

### Blue Team

- Offline PCAP analysis using TShark
- Authorized localhost packet capture
- Private raw packet evidence storage
- Evidence checksums and defensive reporting

### Purple Team

- Assessment and network traffic evidence correlation
- Evidence attribution and integrity verification
- Combined security assessment reports

### Application Architecture

- CustomTkinter graphical interface
- Local Ollama integration
- Managed background workers
- Validated configuration management
- Target enrollment and authorization controls
- Structured activity auditing
- Regression testing and recovery checkpoints

## Development Environment

- Parrot OS
- Python 3.13
- Python virtual environment
- Nmap
- TShark and Wireshark
- Ollama
- Qwen 2.5 3B

The verified deployment uses a Parrot OS virtual
machine and a separate Windows Ollama host.

## Launch

From the project directory:

    source .venv/bin/activate
    python -m gui.app

## Testing

The distribution includes portable regression tests. The full 1,473-check development suite is maintained separately.

    python -m unittest discover -s tests -v

## Responsible Use

VERRAL is intended for controlled, explicitly
authorized security assessments.

Enrollment alone does not grant assessment permission.
Live operations require appropriate authorization
and application scope validation.

Raw packet captures may contain sensitive information
and must be handled appropriately.

AI-generated assessments require independent
verification. Detected services do not establish
confirmed vulnerabilities.

## Development Status

Version 1.0.0 is the initial release.

Performance benchmarking and additional modules
are planned for later versions.

## Creator

Conceived and directed by Chris Connell.

Developed with ChatGPT assistance in software
architecture, programming, testing, and documentation.


## License

VERRAL's original project source code is licensed
under the GNU General Public License version 3 only
(GPL-3.0-only).

See the LICENSE file for the complete license terms.

Third-party tools, libraries, and AI models remain
subject to their respective licenses.

See THIRD_PARTY_NOTICES.md for dependency information.
