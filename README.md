# VERRAL v1.0.0 — Official Release Update

**Verifiable Evidence Review, Reporting and Audit Logs**

*Intelligence guided by evidence, integrity, and accountability.*

![Version](https://img.shields.io/badge/version-1.0.0-blue)
![License](https://img.shields.io/badge/license-GPL--3.0-green)
![Regression Checks](https://img.shields.io/badge/regression%20checks-1473%20passed-brightgreen)

**Creator:** Chris Connell  
**Release date:** December 21, 2026  
**Version:** 1.0.0

## Project Evolution

Originally developed as AI Pentester, the project has officially evolved into **VERRAL**, a locally hosted, modular AI-assisted purple team cybersecurity assessment framework.

Version 1.0.0 represents the culmination of incremental development, regression testing, application reliability improvements, security tool integration, and release verification.

The original philosophical foundation remains unchanged:

**How can an intelligent system exercise judgment while remaining accountable to the principles that govern its actions?**

## What's New in Version 1.0.0

- Official VERRAL branding and version identification.
- Integrated Nmap and TShark functionality.
- Live network traffic capture.
- Red Team, Blue Team, and Purple Team assessment workflows.
- Cross-tool evidence review.
- AI-assisted network traffic interpretation.
- Target authorization lifecycle management.
- Improved graphical user interface.
- Managed application operations.
- Application-state protection.
- Structured assessment reporting.
- Persistent audit logging.
- SHA-256 integrity verification.
- Verified backup and recovery procedures.
- First-time installation initialization.
- GPL-3.0 licensing.

## Operational Capabilities

| Assessment mode | Purpose |
| --- | --- |
| Red Team | Authorized active network reconnaissance and security assessment using Nmap. |
| Blue Team | Network traffic observation and defensive evidence analysis using TShark. |
| Purple Team | Combined review of active reconnaissance and passive network evidence. |

All three workflows operate within a framework emphasizing authorization, evidence, accountability, and human oversight.

These capabilities do not constitute comprehensive autonomous penetration testing or enterprise-grade threat detection.

## Version 1.0.0 Release Verification

| Verification category | Reported result |
| --- | --- |
| Final regression checks | 1,473 passed |
| Visual interface verification | 11/11 passed |
| Live GUI network capture | PASS |
| Source compilation | PASS |
| First-time installation verification | PASS |
| Configuration initialization | PASS |
| Existing configuration preservation | PASS |
| Authorization registry validation | PASS |
| Initial authorization boundary | PASS |
| Backup and recovery verification | PASS |

These results represent internal development and release verification. They do not establish independent security certification, formal performance benchmarks, or the absence of software defects.

## Development Progress

| Development milestone | Reported verification |
| --- | ---: |
| Original AI Pentester foundation | 466/466 |
| Application reliability expansion | 818/818 |
| Application-state protection | 1,181/1,181 |
| VERRAL v1.0.0 release | 1,473 checks passed |

These figures represent separate development checkpoints and potentially overlapping verification scopes. They are not cumulative totals.

## Installation and Documentation

Version 1.0.0 introduces a verified application initialization process.

Refer to the repository's installation documentation and dependency requirements for setup instructions.

VERRAL continues to utilize local AI inference through Ollama, with Qwen 2.5 3B serving as the tested development model.

## Future Development

Development beyond Version 1.0.0 will explore:

- Formal performance benchmarking.
- Enhanced assessment review workflows.
- Expanded cross-tool evidence correlation.
- Additional cybersecurity tool integration.
- Improved defensive investigation capabilities.
- Expanded forensic evidence handling.
- Alternative local language models.
- AI interpretation accuracy evaluation.
- Application performance optimization.
- Independent security and code review.
- Community feedback and contributions.

Formal benchmarking has intentionally been deferred to future versions to preserve the lightweight design of Version 1.0.0.

## Creator and Development Attribution

VERRAL was conceived and directed by Chris Connell, with ChatGPT assisting in software architecture, implementation, debugging, testing, and documentation.

The project represents an ongoing exploration of human-directed, AI-assisted software engineering and accountable intelligent systems.

## Responsible Use

VERRAL is intended for authorized cybersecurity assessment, education, research, and controlled laboratory experimentation.

All network assessment and traffic capture activities must remain within explicitly authorized boundaries.

AI-generated interpretations require human review.

## License Update

Copyright © 2026 Chris Connell.

VERRAL v1.0.0 is distributed under the GNU General Public License, Version 3 only (GPL-3.0-only).

Refer to the repository's LICENSE file for the complete license terms.

---

## Historical Project Documentation

The original AI Pentester documentation is preserved below as a historical record of the project's development prior to the VERRAL v1.0.0 release.

Development statuses, planned features, verification results, and licensing statements in the historical documentation reflect earlier project checkpoints and may have been superseded by the release update above.

---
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


---

## Release 1.1.0

### Less navigation. More investigation.

VERRAL 1.1 introduces a more connected and flexible
Purple Team investigation environment.

### What's new

- Red Team, Blue Team and Purple Team color schemes.
- Instant team color switching.
- Light, dark and system appearance choices.
- Improved target enrollment and authorization workflows.
- In-workspace authorization controls.
- Configurable lab network policies.
- Expanded live capture duration and packet limits.
- Authorized capture endpoint selection.
- Integrated Blue Team evidence correlation workspace.
- Automatic packet evidence handoff between workspaces.
- Continued evidence integrity and audit protections.

### Quality assurance

The pre-release regression suite passed 1,598 checks,
including application, activity reader and statistics tests.
Offline analysis, Purple Team correlation and synthetic
localhost live capture workflows were also verified.

License: GNU General Public License v3.0.

Created by Chris Connell.
