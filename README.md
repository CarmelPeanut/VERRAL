# VERRAL v2.0.0 — Phoronix Performance Benchmark

**Verifiable Evidence Review, Reporting and Audit Logs**

*Apparently, passing thousands of regression tests wasn't enough. So we put a stopwatch on it.*

![Version](https://img.shields.io/badge/version-2.0.0-blue)
![Benchmark](https://img.shields.io/badge/benchmark-Phoronix-orange)
![Processing Time](https://img.shields.io/badge/processing-97.67ms-brightgreen)
![Throughput](https://img.shields.io/badge/throughput-51%2C192%20records%2Fs-brightgreen)
![Regression](https://img.shields.io/badge/regression-505%2F505-brightgreen)
![Integrity](https://img.shields.io/badge/integrity-194%2F194-brightgreen)

**Creator and Developer:** Chris Connell  
**Current public release:** v2.0.0  
**Benchmark conducted:** December 27, 2026  
**Documentation updated:** December 30, 2026

[Download VERRAL v2.0.0 — Autonomous Purple Team Workspace](https://github.com/CarmelPeanut/VERRAL/releases/tag/v2.0.0)

## Phoronix Test Suite Benchmark Results

VERRAL v2.0.0 has successfully completed an experimental performance evaluation using Phoronix Test Suite 10.8.4 and a custom benchmark profile designed to evaluate offline packet metadata processing, traffic summarization, and evidence correlation.

The benchmark establishes a measurable performance baseline for future development, optimization, and comparative evaluation.

| Performance metric | Result |
| --- | ---: |
| Average processing time | 97.67 ms |
| Median processing time | 98.79 ms |
| Fastest trial | 94.03 ms |
| Slowest trial | 101.06 ms |
| Estimated processing throughput | 51,192 records/sec |
| Phoronix-reported deviation | 2.63% |
| Benchmark trials | 7 |
| Measured iterations | 280 |
| Records processed per iteration | 5,000 |
| Total synthetic record instances processed | 1,400,000 |
| Public distribution regression tests | 505/505 passed |
| Source integrity checks | 194/194 passed |

**Over 1.4 million synthetic record instances processed. Because evidence shouldn't have to wait for your coffee to finish brewing.**

## Benchmark Trial Results

| Trial | Average processing time |
| --- | ---: |
| 1 | 94.62 ms |
| 2 | 101.06 ms |
| 3 | 98.96 ms |
| 4 | 99.20 ms |
| 5 | 98.79 ms |
| 6 | 94.03 ms |
| 7 | 97.05 ms |
| **Overall average** | **97.67 ms** |

Each trial consisted of 40 measured iterations following a warm-up iteration.

Lower processing times represent better performance for this particular workload.

## Benchmark Methodology

The experimental benchmark evaluates three complementary VERRAL components:

- Packet metadata parsing.
- Network traffic summarization.
- Purple Team evidence correlation.

Each iteration processes 5,000 synthetic packet metadata records and performs correctness assertions to verify that the resulting evidence is interpreted as expected.

The benchmark also verifies that synthetic observations are not incorrectly represented as confirmed vulnerabilities.

Performance without correctness is just a faster way of being wrong.

## Benchmark Environment

| Component | Configuration |
| --- | --- |
| Benchmark framework | Phoronix Test Suite 10.8.4 |
| Custom test profile | local/verral-evidence-1.0.0 |
| Operating system | Debian GNU/Linux 13 |
| Processor reported by test suite | AMD EPYC 9V74 |
| Environment | Linux container |
| Available memory reported | 10 GB |
| Python version | 3.13.5 |
| CPU affinity | One available logical CPU |

The benchmark was executed in a separate testing environment from VERRAL's ordinary consumer laptop development environment.

Container-reported hardware information may not represent the complete physical host configuration.

## Verification and Integrity

VERRAL's benchmark evaluation was accompanied by verification of the public software distribution.

- 505/505 public regression tests passed.
- 194/194 source integrity checks passed.
- SHA-256 source verification performed.
- Benchmark correctness assertions passed.
- Original Phoronix result data preserved.
- Custom benchmark profile and workload preserved.
- Raw trial output and verification logs preserved.

These results complement the 2,046 reported development verification checks completed during the original Version 2.0.0 release process.

Development regression tests, public distribution tests, integrity checks, and performance measurements represent separate verification scopes.

**Confidence is good. Confidence with reproducible evidence is better.**

## Benchmark Scope and Limitations

This evaluation was performed using a locally authored, experimental Phoronix Test Suite profile.

The results:

- Establish a baseline for VERRAL's synthetic offline evidence-processing workload.
- Do not measure physical network capture throughput.
- Do not measure live Nmap or TShark execution.
- Do not measure Ollama or language model inference performance.
- Do not establish comparative superiority over other cybersecurity applications.
- Do not represent official Phoronix certification or independent external validation.

The benchmark results were not uploaded to OpenBenchmarking.org.

The original benchmark materials have been preserved for reproducibility and future evaluation.

## Future Performance Evaluation

VERRAL's continued development will incorporate measurable evaluation across:

- Network evidence processing.
- AI interpretation accuracy.
- Investigative workflow efficiency.
- Evidence correlation accuracy.
- CPU and memory utilization.
- Graphical interface responsiveness.
- Defensive investigation capabilities.
- Model and hardware compatibility.
- Comparative cybersecurity application performance.

An independent evaluation framework, provisionally named VERRAL-EVAL, is also planned as a separate project.

Its objective will be to provide reproducible, application-independent evaluation methodologies for AI-assisted cybersecurity frameworks through standardized workloads, transparent scoring, documented testing conditions, and comparable results.

The objective is not to manufacture favorable rankings.

It is to establish meaningful evidence of performance, including identifying where improvements are needed.

## The Bigger Picture

VERRAL remains committed to developing powerful, accessible, transparent, and reliable cybersecurity software that benefits others.

The project continues to prioritize education alongside automation, evidence alongside interpretation, and accountability alongside intelligent investigative assistance.

The capabilities grow. The principles remain.

---

**VERRAL — Created and directed by Chris Connell**

*Made to investigate. Built to teach. Designed to evolve.*

**Version 2.0.0 — Now with receipts, timestamps, and a stopwatch.**

---

## Previous Release Documentation and Development History

The following documentation preserves VERRAL's previous releases, development milestones, strategic roadmaps, and verification history.

---

# VERRAL v2.0.0 — Autonomous Purple Team Workspace

**Verifiable Evidence Review, Reporting and Audit Logs**

*It started with a port scanner. Apparently, that wasn't enough.*

![Version](https://img.shields.io/badge/version-2.0.0-blue)
![Verification](https://img.shields.io/badge/verification%20checks-2046%20passed-brightgreen)
![Failures](https://img.shields.io/badge/regression%20failures-0-brightgreen)
![License](https://img.shields.io/badge/license-GPL--3.0-green)
![Release](https://img.shields.io/badge/release-published-brightgreen)
![AI](https://img.shields.io/badge/AI-Local%20First-purple)

**Creator:** Chris Connell  
**Current public release:** v2.0.0  
**Release date:** December 27, 2026  
**Release status:** Officially published

[Download VERRAL v2.0.0](https://github.com/CarmelPeanut/VERRAL/releases/tag/v2.0.0)

## Welcome to VERRAL 2.0

VERRAL has officially entered its second generation as an AI-first cybersecurity investigation framework.

Version 2.0.0 introduces the Autonomous Purple Team Workspace, bringing conversational investigation, cybersecurity tools, persistent evidence, structured reporting, and supervised AI-assisted operations together within a unified investigative environment.

The framework has evolved beyond simply interpreting network observations. It now provides a more connected environment for conducting investigations, examining evidence, and coordinating authorized cybersecurity operations.

**Less clicking. More thinking. Better investigating.**

## What's New in Version 2.0.0?

### Conversational Investigation

- Expanded natural-language investigative workflows.
- Operator-directed network assessment requests.
- Integrated network traffic capture workflows.
- Conversational access to assessment reporting.
- Improved Agent command interpretation.
- Structured operator task and result management.
- Continued availability of manual investigative tools.

### Evidence Intelligence

- Authorized packet payload inspection.
- Persistent investigative evidence.
- Expanded Purple Team evidence correlation.
- Improved integration between reconnaissance and defensive observations.
- Structured investigative result management.
- Improved continuity between investigation, analysis, and reporting.

### AI-Assisted Investigative Coordination

- Expanded Agent workspace capabilities.
- Independent persistent Chat, Agent, and Tutor memories.
- Real-time AI response streaming.
- Selectable compatible AI models.
- Configurable hardware performance profiles.
- Model-independent conversation memory.
- Local-first AI processing.
- Operator oversight and authorized execution boundaries.

Autonomous investigative assistance does not imply unrestricted terminal access or unsupervised execution outside an authorized scope.

*Intelligent enough to assist. Disciplined enough to stay accountable.*

## The VERRAL Workspace

| Component | Primary function |
| --- | --- |
| Red Team | Authorized reconnaissance and security assessment |
| Blue Team | Network observation and defensive investigation |
| Purple Team | Cross-tool evidence correlation and investigative synthesis |
| Chat | Technical research and analytical discussion |
| Agent | Supervised AI-assisted investigative coordination |
| Tutor | Cybersecurity education and guided learning |

VERRAL brings complementary investigative disciplines together rather than treating them as disconnected applications.

## Official Release Verification

| Verification category | Result |
| --- | ---: |
| Development unit tests | 2,012 passed |
| Additional activity reader checks | 12 passed |
| Additional activity statistics checks | 22 passed |
| **Total reported verification checks** | **2,046 passed** |
| Test modules | 139 |
| Final regression failures | 0 |
| Unit test execution time | 14.304 seconds |
| Configuration preservation | PASS |
| Previous release integrity | PASS |
| Distribution integrity | PASS |
| Clean public installation | PASS |
| Remote GitHub commit verification | PASS |
| Remote GitHub tag verification | PASS |
| Official release publication | PASS |

**Release commit:** `256ec5d`

**Release tag:** `v2.0.0`

*Over 2,000 verification checks. Apparently, "trust me, it works" wasn't sufficient documentation.*




# VERRAL v1.2.5 — AI-First Workspace

## VERRAL 2.0.0 — Autonomous Purple Team Workspace

VERRAL 2.0.0 focuses on practical operator value through
conversational execution, coordinated security workflows,
persistent evidence, and automatic reporting.

### Agent command examples

| Instruction | Result |
|---|---|
| `Scan 127.0.0.1:8000 and generate a report` | Targeted Nmap assessment, AI analysis, and JSON/Markdown reports |
| `Capture UDP traffic on port 8080 for 5 seconds` | Live TShark packet capture |
| `Capture TCP port 443 for 5 seconds and generate a report` | Capture, offline analysis, and report generation in one workflow |
| `Analyze selected capture` | Offline Blue Team analysis and JSON report |
| `Explore selected capture` | Packet-level investigation |
| `Show payload of packet 1` | Local hexadecimal and ASCII payload inspection |
| `Correlate selected report and capture` | Purple Team evidence correlation and report |
| `Show agent commands` | Available conversational commands |

### What's new

- Structured conversational assessment and capture requests.
- Automatic report generation and return to VERRAL Workspace.
- Coordinated capture-to-analysis execution.
- Persistent local packet payload evidence in Agent conversations.
- Raw local evidence excluded from automatic AI requests and
  ordinary conversation exports.
- Evidence checksum verification across investigation stages.
- Preservation of selected capture endpoints and correlation files
  across navigation within the application session.
- Existing Chat, Agent, Tutor, and manual team workflows retained.
- No additional Python dependencies.

VERRAL uses supported conversational commands rather than
unrestricted shell execution. Assessments use the configured
authorized target. Live capture uses an authorized endpoint
selected in Blue Team. Purple Team correlation requires a selected
Nmap report and packet capture.

AI assessments remain unverified interpretations of evidence.
Metadata correlation by itself does not confirm vulnerabilities.

### Development verification

- 2,012 unit tests passed.
- 34 additional standalone regression checks passed.
- Real localhost Nmap and Ollama assessment verified.
- Real TShark capture, analysis, and reporting verified.
- Persistent raw evidence and graphical workflows verified.
- Previous release and private configuration integrity verified.

These development results are not claims of complete Nmap or
Wireshark feature parity.

**Created by Chris Connell.**


**Verifiable Evidence Review, Reporting and Audit Logs**

*The AI isn't just another feature anymore. It has officially moved into the front office.*

![Version](https://img.shields.io/badge/version-1.2.5-blue)
![Development Tests](https://img.shields.io/badge/development%20tests-1977%20passed-brightgreen)
![Public Tests](https://img.shields.io/badge/public%20tests-470%20passed-brightgreen)
![License](https://img.shields.io/badge/license-GPL--3.0-green)

**Creator:** Chris Connell  
**Current version:** v1.2.5  
**Development update:** December 26, 2026

[Explore VERRAL v1.2.5](https://github.com/CarmelPeanut/VERRAL/tree/v1.2.5)

## Welcome to the VERRAL Workspace

VERRAL has officially taken another step toward becoming a comprehensive AI-first cybersecurity investigation environment.

Rather than treating artificial intelligence as a secondary feature within a traditional cybersecurity application, Version 1.2.5 places the AI workspace at the center of the user experience.

The tools are still there. The evidence is still there. The investigator is still in control.

There's simply less wandering around the interface looking for the intelligence.

## What's New in v1.2.5?

- New VERRAL Workspace branding.
- AI-first application startup experience.
- Automatic transition from the Dashboard to the Agent workspace after five seconds.
- User interaction cancels the automatic transition.
- Configurable startup workspace preferences.
- Preservation of independent Chat, Agent, and Tutor conversation histories.
- Continued availability of manual cybersecurity tools.
- Preservation of existing configuration and investigative capabilities.
- Continued local-first AI processing.

The startup transition does not automatically initiate scans, execute investigative tools, or submit requests to the AI.

VERRAL knows how to make an entrance without immediately touching everything.

## Three AI Workspaces. Three Distinct Purposes.

| Workspace | Purpose |
| --- | --- |
| Chat | Research, technical discussions, and analytical reasoning |
| Agent | Supervised cybersecurity investigation and evidence interpretation |
| Tutor | Cybersecurity education, guided learning, and knowledge development |

Each workspace maintains independent persistent memory, allowing users to switch between conversations, investigations, and educational activities without losing their context.

Combined with selectable AI models and configurable hardware performance profiles, VERRAL provides an increasingly personalized investigative environment.

**Why settle for one AI personality when you can have three that actually remember what you're talking about?**

## From Tool Collection to Investigation Workspace

VERRAL brings together complementary cybersecurity capabilities within a unified application.

- Nmap network reconnaissance.
- TShark network traffic analysis.
- Packet exploration.
- Red Team investigative workflows.
- Blue Team defensive investigation.
- Purple Team evidence correlation.
- Persistent AI conversation memory.
- Real-time response streaming.
- Selectable compatible AI models.
- Structured assessment reporting.
- Auditable investigative activity.
- Integrated cybersecurity education.

The objective is not simply to accumulate tools.

It is to make those tools work together intelligently.

## Development Verification

| Verification category | Reported result |
| --- | ---: |
| Development unit tests | 1,977 passed |
| Additional activity checks | 34 passed |
| Public installation tests | 470 passed |
| Development regression failures | 0 |
| Configuration preservation | PASS |
| Previous release integrity | PASS |
| Backup verification | PASS |
| SHA-256 integrity verification | PASS |
| Remote GitHub commit verification | PASS |
| Remote version tag verification | PASS |

**GitHub commit:** `ef99dc1`

These results represent internal development and distribution verification. Individual testing scopes may overlap and are not cumulative totals or independent security certification.

*Other people count features. We count features that survived regression testing.*

## Release Evolution

| Version | Development milestone | Status |
| --- | --- | --- |
| v1.0.0 | Initial Purple Team Framework | Released |
| v1.1.0 | Enhanced

# VERRAL v1.2.5

## AI-First Workspace

VERRAL continues its evolution toward an AI-centered cybersecurity
workstation, bringing conversational assistance, investigation tools
and educational capabilities into a unified workspace.

### What's new

- **VERRAL Workspace:** replaces the former AI Chat interface.
- **Five-second startup dashboard:** automatically opens the workspace
  in Agent mode unless the operator interacts with the application.
- **Independent AI modes:** Chat, Agent and Tutor retain their separate
  persistent conversations.
- **Configurable startup:** choose VERRAL Workspace or Dashboard under
  Settings > Appearance > Application Startup.
- **Manual navigation retained:** Red Team, Blue Team, Purple Team,
  Reports, History and Settings remain accessible.
- **Non-blocking startup:** navigation does not automatically initiate
  scans, AI requests or other investigation tasks.

### Release verification

| Verification | Result |
| --- | --- |
| Development unittest cases | 1,977 passed |
| Additional activity verification checks | 34 passed |
| Graphical startup verification | Passed |
| Startup preference persistence | Passed |
| Independent conversation integrity | Passed |
| Previous release integrity | Passed |

### Development direction

This release establishes VERRAL Workspace as the primary interface
for future AI-guided investigations and tool integration.

VERRAL preserves operator control, evidence integrity, local-first
AI processing and its existing assessment scope boundaries.

**Automate. Investigate. Educate.**

Created by Chris Connell.

See [INSTALL.md](INSTALL.md) for installation instructions.

---

## Historical release documentation

# VERRAL — Christmas Eve Development Update

**Verifiable Evidence Review, Reporting and Audit Logs**

*Three AI workspaces. One investigation framework. Zero interest in standing still.*

**Creator:** Chris Connell  
**Updated:** December 24, 2026  
**Latest reported public release:** v1.2.3  
**Latest development milestone:** v1.2.4

[Explore VERRAL Releases](https://github.com/CarmelPeanut/VERRAL/releases)

## What's New?

VERRAL is evolving from an AI-assisted purple team assessment tool into a flexible, comprehensive cybersecurity investigation framework.

Two additional releases have strengthened its AI architecture, while a subsequent development milestone has further refined operator controls and investigative reliability.

Apparently, one AI conversation window wasn't ambitious enough.

## v1.2.2 — AI Interaction and Persistent Memory

VERRAL now provides three distinct AI workspaces with independent, locally stored conversation histories.

| Workspace | Purpose |
| --- | --- |
| Chat | Research, technical questions, and analytical discussion |
| Agent | Evidence interpretation and supervised investigative assistance |
| Tutor | Cybersecurity education and guided learning |

### Key Improvements

- Three independent persistent AI workspaces.
- Locally stored conversation memory.
- Conversation continuity across application restarts.
- Scrollable conversation histories.
- Real-time AI response streaming.
- Response cancellation.
- Improved AI responsiveness.
- Specialized conversational, investigative, and educational contexts.

Switching between workspaces no longer needs to mean leaving the conversation behind.

## v1.2.3 — AI Flexibility and Performance Optimization

**Your framework. Your choice of AI model.**

VERRAL is no longer architecturally committed to a single language model. Users can configure compatible models and adjust AI settings to suit their available computing resources.

### Key Improvements

- Selectable compatible AI models through Ollama.
- Configurable AI provider and endpoint settings.
- Model-independent persistent memory.
- Improved context optimization.
- Configurable hardware performance profiles.
- Local-first AI processing.
- A foundation for future AI provider integrations.

### Hardware Performance Profiles

| Profile | Purpose |
| --- | --- |
| Lightweight | Efficient operation on resource-constrained systems |
| Balanced | General-purpose AI interaction and investigation |
| Performance | Expanded processing capabilities on more powerful systems |

Ollama remains the supported AI inference provider. Broader local and cloud AI provider integrations remain future development objectives.

Cloud processing will be explicitly optional, never an automatic fallback.

*Artificial intelligence should adapt to

# VERRAL v1.2.4

## Connected Investigation and Operator Control

**Verifiable Evidence Review, Reporting and Audit Logs**

**Automate. Investigate. Educate.**

### What's new

- Streamlined manual assessment and evidence analysis workflows.
- Manual Stop Scan control with managed cancellation.
- Direct Agent commands using existing investigation tools.
- Agent-driven Packet Explorer and offline traffic analysis.
- Capture selection preserved across workspaces.
- Simplified manual Live Capture.
- Independent viewing of previously collected raw evidence.
- Integrated Agent command instructions.
- Existing evidence integrity checks and audit logging preserved.

### Direct Agent commands

- `scan selected target`
- `explore selected capture`
- `analyze selected capture`
- `show my reports`
- `show agent commands`

Direct commands use existing managed operations. New network
assessments remain within the configured authorized scope.

### Release verification

- 1,961 development tests passed.
- Managed scan cancellation GUI smoke test passed.
- Agent-driven offline TShark smoke test passed.
- Synthetic localhost Live Capture smoke test passed.
- Independent raw evidence access verified.
- Previous release integrity preserved.

### Known limitation

Stopping an assessment during non-streaming AI analysis may
require waiting for the pending AI request to return.

### License

GNU General Public License v3.0.

Created by Chris Connell.

**Less navigation. More investigation.**

---

## Previous release documentation

# VERRAL v1.2.3

**Verifiable Evidence Review, Reporting and Audit Logs**

## AI Flexibility and Performance Optimization

**Automate. Investigate. Educate.**

### What's new

- Model-independent AI provider architecture.
- Selectable installed Ollama models.
- Configurable local AI server endpoints.
- Lightweight, Balanced and Performance hardware profiles.
- Hardware-aware conversation context management.
- Dynamic model identification throughout the interface.
- Updated AI Setup guide.
- Local-first HTTP connection protections.
- Persistent, independent Chat, Agent and Tutor workspaces.

Ollama remains the supported AI provider in this release.
Additional provider integrations are planned for future versions.

### Live performance baseline

| Measurement | Lightweight | Balanced |
|---|---:|---:|
| Context messages | 8 | 14 |
| First response | 10.08 s | 12.29 s |
| Total generation | 14.94 s | 18.96 s |

The Lightweight profile completed this initial benchmark approximately
21.2% faster. Results reflect individual runs using Qwen 2.5 3B
on the development hardware and are not universal performance guarantees.

### Verification

- 1,934 development unit tests.
- 34 additional activity tests.
- Streaming and cancellation verification.
- Independent workspace persistence and restoration.
- Live Ollama benchmark.
- Verified SHA-256 source and recovery checkpoints.

### Installation

See [INSTALL.md](INSTALL.md) for configuration instructions.

Released under the GNU General Public License v3.

Created by Chris Connell.

<!-- VERRAL 1.2.3 release notes end -->

---

# VERRAL v1.2.2

## AI Architecture and Persistent Memory

**Verifiable Evidence Review, Reporting and Audit Logs**

**Automate. Investigate. Educate.**

VERRAL 1.2.2 introduces independent, persistent AI workspaces
designed to support continuous investigation and learning.

### New capabilities

- Independent Chat, Agent and Tutor conversations.
- Local SQLite conversation storage.
- Automatic conversation restoration across application restarts.
- Incremental AI response streaming.
- Responsive, scrollable conversation transcripts.
- Stop Generation with elapsed generation status.
- Preservation of interrupted questions and partial responses.
- Independent conversation clearing and JSON exports.
- Concise response instructions with examples when useful or requested.

### Privacy and reliability

Conversation memory is stored locally. Exported conversations may
contain private information and should be handled accordingly.

Interrupted responses remain visible but are excluded from automatic
model context. Stopping generation is cooperative and may wait for
the next server response or network timeout.

Existing mixed-mode legacy conversation files are preserved but are
not automatically imported.

### Release verification

Development regression tests, graphical streaming tests, real Ollama
interaction, source integrity verification and Windows backup
verification were completed.

### Next release: v1.2.3

Planned improvements include configurable AI models, provider
flexibility, hardware profiles and performance optimization.

**Less navigation. More investigation.**

Created by Chris Connell.

Licensed under GNU GPL v3.

---

## Previous release and historical documentation

# VERRAL — AI Architecture and Development Roadmap Update

**Verifiable Evidence Review, Reporting and Audit Logs**

*Intelligence guided by evidence, integrity, and accountability.*

**Creator:** Chris Connell  
**Current public release:** v1.2.1  
**Roadmap updated:** December 23, 2026

[Download VERRAL v1.2.1](https://github.com/CarmelPeanut/VERRAL/releases/tag/v1.2.1)

## Strategic Development Update

Following the release of VERRAL v1.2.1, development will focus on improving the framework's artificial intelligence architecture, conversational experience, persistent memory, model flexibility, and computational efficiency.

To distribute the development workload and preserve established functionality, these improvements will be implemented across two releases before the transition to Version 2.0.

## Updated Release Roadmap

| Version | Development focus | Status |
| --- | --- | --- |
| v1.0.0 | Initial Purple Team Framework | Released |
| v1.1.0 | Enhanced Investigative Workflows | Released |
| v1.1.1 | Guided Investigation and Education | Released |
| v1.2.1 | Environment Flexibility and Workflow Optimization | Released |
| v1.2.2 | AI Interaction and Persistent Memory | Planned |
| v1.2.3 | AI Flexibility and Optimization | Planned |
| v2.0 | Expanded Investigative Intelligence | Planned |
| v2.1 | Defensive Intelligence and Supervised Autonomy | Planned |
| Future releases | Advanced correlation, benchmarking, scalability, and interface modernization | Planned |

## v1.2.2 — AI Interaction and Persistent Memory

**Development objective: Improve the AI experience.**

Version 1.2.2 will establish three specialized AI workspaces within VERRAL, each possessing independent conversational context and persistent memory.

### Independent AI Workspaces

| Workspace | Primary function |
| --- | --- |
| Chat | General conversation, cybersecurity research, and analytical discussion |
| Agent | Investigation planning, evidence interpretation, and authorized investigative assistance |
| Tutor | Cybersecurity education, guided learning, and personalized instruction |

### Proposed Persistent Memory Capabilities

- Three independent conversation histories.
- Persistent memory across application restarts.
- Automatic conversation saving and restoration.
- Workspace-specific AI instructions.
- Independent context management.
- Individual memory deletion and export controls.
- Local database storage, with SQLite as the proposed technology.
- Preservation of existing conversation history during migration.
- Clear separation of conversational, investigative, and educational context.

Each workspace will maintain its own identity and purpose while remaining compatible with a shared AI inference engine.

Historical investigative observations will remain distinguishable from current verified evidence.

### Conversational Interface Improvements

Version 1.2.2 will introduce a continuous, scrollable conversation experience rather than displaying AI responses as individual output dumps.

Proposed functionality includes:

- Continuous multi-message conversations.
- Scrollable conversation history.
- Incremental AI response streaming.
- Automatic scrolling during response generation.
- Manual navigation through previous messages.
- Automatic scrolling that pauses when reviewing earlier messages.
- Clear identification of user and AI messages.
- Visible active workspace indicators.
- Response generation cancellation.
- Configurable response timeouts.
- Preservation of conversation state when switching workspaces.
- Responsive graphical interface during AI inference.

The objective is to establish an intuitive AI interaction experience while preserving VERRAL's existing graphical interface and investigative functionality.

## v1.2.3 — AI Flexibility and Optimization

**Development objective: Expand AI compatibility and efficiency.**

Version 1.2.3 will build upon the persistent AI infrastructure established in Version 1.2.2.

The release will focus on making VERRAL model-agnostic rather than permanently dependent on a single language model or AI provider.

### Proposed Capabilities

- Provider-independent AI architecture.
- Modular AI provider adapters.
- Selectable compatible language models.
- AI model discovery and configuration.
- Model-independent persistent memory.
- Configurable hardware performance profiles.
- Advanced context management.
- Long-term conversation summarization.
- Relevant historical memory retrieval.
- Optional, explicitly selected cross-workspace context sharing.
- AI inference optimization.
- Improved error handling and connection management.
- AI response performance measurements.
- CPU and memory utilization evaluation.

### AI Provider Philosophy

Ollama will remain the default AI inference provider, with local processing preferred.

The architecture will support future integration of alternative local and cloud-based AI providers through modular adapters.

Cloud-based AI services will be explicitly optional, with transparent data-sharing choices and secure credential management.

Changing AI models or providers should not erase stored conversation histories.

VERRAL's investigative policies, authorization mechanisms, and audit infrastructure will remain independent of the selected AI provider.

### Proposed Hardware Performance Profiles

| Profile | Intended purpose |
| --- | --- |
| Economy | Operation on systems with limited computing resources |
| Balanced | General-purpose AI interaction and investigation |
| Performance | Expanded AI context and processing on more capable systems |

Profile configurations will be established through practical testing rather than predetermined resource restrictions.

## Proposed AI Architecture

```text
                  VERRAL AI INTERFACE
                          |
          +---------------+---------------+
          |               |               |
         CHAT           AGENT           TUTOR
          |               |               |
     Independent     Independent     Independent
        Memory          Memory          Memory
          |               |               |
          +---------------+---------------+
                          |
                Context Management
                          |
                 AI Provider Adapter
                          |
          +---------------+---------------+
          |               |               |
       Ollama        Other Local      Optional Cloud
       Default          Models         AI Providers
```

This architecture is intended to support specialized AI behavior without requiring three separate language models to operate simultaneously.

## v2.0 — Expanded Investigative Intelligence

Following completion of the AI architecture improvements, Version 2.0 will focus on expanding VERRAL's investigative capabilities.

Proposed priorities include:

- CVE and vulnerability intelligence integration.
- Vulnerability intelligence correlation.
- Remediation-oriented recommendations.
- Passive Open-Source Intelligence (OSINT).
- Modular web crawler integration.
- Authorized web resource discovery.
- Expanded evidence collection.
- Enhanced cross-tool evidence correlation.
- Intelligence-enriched investigative reporting.

## v2.1 — Defensive Intelligence and Supervised Autonomy

Version 2.1 will expand defensive investigative capabilities while introducing increasingly sophisticated AI-assisted investigative coordination

# VERRAL v1.2.1

## Environment Flexibility and Workflow Optimization

**Created by Chris Connell**

VERRAL is a locally hosted, supervised, AI-assisted
Purple Team security assessment framework.

Version 1.2.1 expands VERRAL beyond a single laboratory
environment through configurable network policies,
reusable endpoint profiles, and integrated assessment
and packet capture workflows.

## What's New

### Network Environment Management

- Selectable localhost, virtual laboratory, and
  authorized private network environments.
- Configurable direct and routed network policies.
- Support for authorized endpoints on physical networks.
- Route verification before remote assessments.
- Network environment creation, modification, and removal.

### Assessment Profiles

- Reusable and individually configurable endpoint profiles.
- General and profile-targeted assessment modes.
- Configurable expected TCP service ports.
- Integrated graphical profile management.
- Authorized target retirement without deleting
  historical assessment evidence.

### Network Traffic Investigation

- Automatic capture endpoint selection.
- Automatic port suggestions from selected profiles.
- Manually adjustable capture parameters.
- Support for authorized routed network captures.
- Continued integration with Packet Explorer and
  Purple Team evidence correlation.

Packet capture is limited to traffic visible to the
selected interface and authorized endpoints. It does
not automatically monitor every device on a Wi-Fi network.

### AI Analysis and Reporting

- Profile-aware assessment metadata.
- Accurate targeted assessment scope in reports.
- Deterministic handling of empty scan evidence.
- Evidence retention when the AI service is unavailable.
- Improved evidence-based analysis instructions.

AI-generated interpretations remain unverified until
independently supported by evidence.

## Release Verification

| Verification | Result |
|---|---|
| Regression tests | 1,785 passed |
| Additional regression tests | 105 |
| Public distribution tests | 240 passed |
| Regression success rate | 100% |
| GUI smoke test | Passed |
| Packet Explorer GUI smoke test | Passed |
| Authorized physical network assessment | Passed |
| Routed packet capture | Passed |
| Live Ollama assessment | Passed |

## Performance Baseline

Measured on the existing development laptop:

| Metric | Result |
|---|---:|
| Regression suite runtime | 13.425 seconds |
| Total elapsed time | 13.937 seconds |
| Peak child process RSS | 69.16 MiB |
| User CPU time | 12.694 seconds |
| System CPU time | 3.339 seconds |

Development hardware:

- Intel Core i5-10210U
- 16 GB system RAM
- Intel integrated graphics
- Parrot Security OS in VirtualBox
- Locally hosted Qwen2.5:3B through Ollama

These measurements describe the regression workload,
not total application or model inference resource usage.

## Updated Development Direction

| Version | Development focus |
|---|---|
| v1.2.1 | Environment flexibility and workflow optimization |
| v1.2.2 | AI responsiveness, hardware profiles, and model flexibility |
| v2.0 | Vulnerability intelligence, passive OSINT, and remediation |
| v2.1 | Defensive intelligence and detection |
| Future releases | Advanced evidence correlation and supervised AI workflows |

Future development will emphasize modular architecture,
model independence, evidence integrity, measured performance,
and operator-controlled investigation.

## Responsible Use

VERRAL is intended for authorized security assessments,
controlled laboratory environments, defensive investigation,
and cybersecurity education.

## Historical Documentation

The following documentation preserves previous releases
and development proposals. Earlier roadmap entries are
historical and may differ from the updated direction above.

---

# VERRAL — Revised Strategic Development Roadmap

**Verifiable Evidence Review, Reporting and Audit Logs**

*Intelligence guided by evidence, integrity, and accountability.*

**Creator:** Chris Connell  
**Current public release:** v1.1.0  
**Roadmap revised:** December 22, 2026

[Current Public Release — VERRAL v1.1.0](https://github.com/CarmelPeanut/VERRAL/releases/tag/v1.1.0)

## Strategic Development Update

VERRAL is evolving toward a comprehensive, locally hosted, AI-assisted cybersecurity investigation framework.

Following further evaluation of the project's long-term objectives, the development roadmap has been expanded to support balanced capability development across Red Team, Blue Team, Purple Team, artificial intelligence, investigative intelligence, application infrastructure, and user experience.

The previous emphasis on minimizing software size has been replaced by a broader commitment to investigative capability, resource efficiency, modularity, and scalability.

**Functionality should not be sacrificed solely to minimize software size.**

VERRAL will instead develop complementary capabilities while measuring and optimizing their resource requirements.

Additional development versions have been introduced to distribute implementation workloads, establish reliable foundations, and allow individual capabilities to mature before increasingly autonomous AI coordination is introduced.

## Revised Release Roadmap

| Version | Development focus | Primary objective | Status |
| --- | --- | --- | --- |
| v1.1.0 | Integrated Purple Team Framework | Establish | Released |
| v1.1.1 | Guided Investigation and Education | Understand | Planned |
| v1.2.1 | Environment Flexibility and Workflow Optimization | Simplify | Planned |
| v2.0 | Expanded Intelligence | Discover | Planned |
| v2.1 | Defensive Intelligence and Detection | Detect | Planned |
| v2.2 | Advanced Purple Team Correlation | Connect | Planned |
| v2.3 | Performance Benchmarking and Optimization | Evaluate | Planned |
| v3.0 | Supervised AI Autonomy | Coordinate | Planned |

This revised roadmap supersedes previous proposed version assignments while preserving their underlying development objectives.

## v1.1.1 — Guided Investigation and Education

**Development objective: Understand the tools.**

This release will focus on making VERRAL's existing cybersecurity capabilities accessible to users with varying levels of practical investigative experience.

### Proposed capabilities

- Optional Guided Investigation mode.
- Step-by-step Red Team investigations.
- Step-by-step Blue Team investigations.
- Guided Purple Team evidence correlation.
- Contextual AI tutoring.
- Practical cybersecurity tool education.
- Explanations of investigative procedures.
- Network observation interpretation.
- Assessment report interpretation.
- Integrated localhost and laboratory exercises.
- Context-sensitive investigative assistance.
- Optional educational features that experienced investigators can disable.

This release will prioritize accessibility and practical understanding without introducing unnecessary changes to established execution mechanisms.

## v1.2.1 — Environment Flexibility and Workflow Optimization

**Development objective: Simplify operation.**

This release will improve VERRAL's adaptability across authorized assessment environments while reducing operational complexity.

### Proposed capabilities

- Configurable local assessment endpoints.
- Improved localhost configuration flexibility.
- Configurable authorized laboratory environments.
- Saved environment profiles.
- Improved target and endpoint management.
- Enhanced evidence handoff.
- Improved Red, Blue, and Purple Team workflows.
- Reduced unnecessary navigation.
- Graphical interface optimization.
- Preliminary usability benchmarking.

The objective is to improve investigative continuity while preserving authorization, accountability, and operational reliability.

## v2.0 — Expanded Intelligence

**Development objective: Discover.**

Version 2.0 will expand VERRAL's intelligence-gathering capabilities, particularly within Red Team and Purple Team investigations.

### Proposed capabilities

- CVE vulnerability intelligence integration.
- National Vulnerability Database intelligence lookup.
- Passive Open-Source Intelligence (OSINT).
- Modular intelligence collection.
- Web crawler integration.
- Authorized web application resource discovery.
- Web-based evidence collection.
- Structured intelligence records.
- AI-assisted intelligence interpretation.
- Correlation of intelligence with existing network observations.
- Evidence source attribution.
- Intelligence-enriched investigative reporting.

### Web Crawler Integration

The proposed web crawler will extend VERRAL's investigative capabilities from network-level observations into application-level resource discovery.

The crawler will operate as a modular investigative component rather than an independent, unrestricted collection system.

Proposed controls include:

- Authorized target boundaries.
- Configurable crawl depth.
- Request rate management.
- Resource consumption monitoring.
- Structured evidence collection.
- Integration with Purple Team evidence correlation.

Web crawling will remain distinct from passive OSINT because it generates requests to target resources.

### Vulnerability Intelligence

Vulnerability intelligence will enrich existing network service observations with potentially relevant known vulnerability information.

Potential vulnerability matches will not automatically be classified as confirmed vulnerabilities.

Evidence, applicability, software configuration, and human review will remain important components of investigative conclusions.

## v2.1 — Defensive Intelligence and Detection

**Development objective: Detect.**

Version 2.1 will expand VERRAL's Blue Team capabilities through defensive intelligence, network intrusion detection, and additional evidence sources.

### Proposed capabilities

- Network intrusion detection integration.
- Evaluation of Suricata as a potential detection engine.
- Network log analysis.
- System log analysis.
- Enhanced protocol analysis.
- Suspicious activity identification.
- Structured security event ingestion.
- Defensive alert interpretation.
- Network evidence enrichment.
- Correlation of detection events with TShark observations.
- AI-assisted defensive investigation.
- Enhanced defensive reporting.

Suricata remains a candidate technology pending evaluation of compatibility, operational requirements, and resource consumption.

The objective is to develop stronger defensive investigative capabilities that complement VERRAL's active reconnaissance and intelligence-gathering functions.

## v2.2 — Advanced Purple Team Evidence Correlation

**Development objective: Connect.**

Version 2.2 will focus on integrating evidence collected across VERRAL's expanding investigative capabilities.

Rather than presenting independent tool outputs, VERRAL will aim to establish a unified investigative context.

### Proposed capabilities

- Advanced cross-tool evidence correlation.
- Standardized evidence formats.
- Unified investigative timelines.
- Relationships between security observations.
- Correlation of reconnaissance and defensive events.
- Vulnerability intelligence correlation.
- OSINT evidence correlation.
- Web application evidence correlation.
- Network traffic and log correlation.
- Evidence confidence assessment.
- Evidence source traceability.
- Persistent investigation context.
- Consolidated investigative reporting.
- AI-assisted synthesis of complementary evidence.

Purple Team correlation will serve as a central architectural component connecting VERRAL's investigative tools.

## v2.3 — Performance Benchmarking and Optimization

**Development objective: Evaluate.**

Version 2.3 will establish a comprehensive benchmarking and optimization program following the expansion of VERRAL's investigative capabilities.

Benchmarking will evaluate individual components and their effectiveness when operating together.

### Proposed benchmarking categories

| Category | Evaluation objective |
| --- | --- |
| Graphical interface | Responsiveness, usability, and navigation efficiency |
| Artificial intelligence | Accuracy, reliability, evidence grounding, and interpretation quality |
| Red Team | Reconnaissance accuracy and investigative effectiveness |
| Blue Team | Detection accuracy and defensive investigative effectiveness |
| Purple Team | Evidence correlation accuracy and investigative usefulness |
| Vulnerability intelligence | Relevance and accuracy of potential vulnerability matches |
| OSINT | Intelligence relevance and source traceability |
| Web crawler | Resource discovery accuracy, efficiency, and resource consumption |
| Intrusion detection | Detection effectiveness and false-positive rates |
| Log analysis | Event identification and interpretation accuracy |
| Resource utilization | CPU, memory, storage, and processing requirements |
| Reporting | Consistency, accuracy, completeness, and traceability |
| Authorization | Operational boundary enforcement |
| Human workflow | Investigation efficiency and practical usability |
| Comparative evaluation | Performance relative to earlier versions and comparable tools where appropriate |

### Optimization objectives

- Identify actual resource limitations.
- Reduce unnecessary processing overhead.
- Improve memory utilization.
- Optimize background operations.
- Improve evidence processing efficiency.
- Evaluate concurrent investigative workloads.
- Preserve established functionality.
- Improve scalability across different hardware configurations.

Benchmarking will utilize reproducible test environments, documented methodologies, and measurable evaluation criteria.

Regression testing and performance benchmarking will remain distinct forms of verification.

## v3.0 — Supervised AI Autonomy

**Development objective: Coordinate.**

Version 3.0 will explore increasingly intelligent investigative planning and supervised operational coordination.

This release will build upon the expanded intelligence, defensive detection, evidence correlation, and benchmarking foundations established in the Version 2 series.

### Proposed capabilities

- Parameter-driven cybersecurity investigations.
- AI-assisted investigative planning.
- Context-aware tool selection.
- Coordinated execution of authorized tools.
- Persistent investigative memory.
- Adaptive investigative workflows.
- Evidence-driven recommendations.
- Adjustable levels of AI autonomy.
- Investigation progress tracking.
- Human-supervised operational management.
- Expanded auditability of AI-generated decisions.
- Unified investigative reporting.
- Comparative autonomy benchmarking.

### Conceptual investigative workflow

```text
Human Investigator
        |
        v
Investigation Parameters
        |
        v
AI-Assisted Investigation Planning
        |
        v
Authorization and Scope Validation
        |
        v
Supervised Tool Coordination
        |
        v
Intelligence and Evidence Collection
        |
        v
Cross-Tool Evidence Correlation
        |
        v
AI-Assisted Interpretation
        |
        v
Evidence-Based Recommendations
        |
        v
Human Review and Reporting
```

Increased AI autonomy will not imply unrestricted operational authority.

Human oversight, authorization, evidence integrity, and accountability will remain foundational requirements.

## Proposed Expanded Architecture

```text
                         VERRAL
                            |
               Investigation Management
                            |
              Authorization and Oversight
                            |
          +-----------------+-----------------+
          |                                   |
       RED TEAM                           BLUE TEAM
          |                                   |
        Nmap                                TShark
   CVE Intelligence                   Intrusion Detection
     Passive OSINT                      Log Analysis
     Web Crawler                       Protocol Analysis
          |                                   |
          +-----------------+-----------------+
                            |
                       PURPLE TEAM
                            |
                Advanced Evidence Correlation
                            |
                Unified Investigation Context
                            |
                  Local AI Interpretation
                            |
              Findings, Reports and Audit Logs
```

This architecture represents proposed future development rather than currently implemented functionality.

## Balanced Capability Development

VERRAL's development strategy recognizes that a comprehensive investigation framework requires complementary capabilities.

| Development component | Strategic objective |
| --- | --- |
| Red Team | Expanded reconnaissance and authorized offensive assessment |
| Blue Team | Expanded detection and defensive investigation |
| Purple Team | Advanced evidence correlation and investigative synthesis |
| Artificial intelligence | Improved interpretation, reasoning, and coordination |
| Intelligence gathering | Broader contextual evidence collection |
| Graphical interface | Accessibility and investigative efficiency |
| Infrastructure | Reliability, integrity, and scalability |
| Performance | Efficient utilization of available computing resources |

The framework will prioritize balanced growth rather than disproportionately expanding one operational component at the expense of another.

## Resource Efficiency and Scalability

VERRAL will no longer treat minimal software size as a primary development constraint.

Instead, development will emphasize:

- Modular architecture.
- On-demand investigative components.
- Configurable resource utilization.
- Efficient memory management.
- Managed background operations.
- Scalable evidence processing.
- Optional resource-intensive dependencies where appropriate.
- Measurable performance optimization.
- Preservation of complementary investigative capabilities.

The existing development laptop will serve as an initial performance and resource utilization baseline.

### Current Development Hardware

| Component | Configuration |
| --- | --- |
| Processor | Intel Core i5-10210U |
| Physical memory | 16 GB |
| Virtual machine memory | 4 GB |
| Graphics | Intel integrated graphics |
| Host operating system | Windows |
| Guest operating system | Parrot OS |
| Local AI hosting | Ollama on Windows host |

This configuration represents the existing development environment, not a permanent hardware limitation or a guaranteed minimum system requirement for future versions.

Resource requirements will be evaluated throughout development.

## Continuous Development Verification

Every future release will continue to emphasize:

- Incremental implementation.
- Regression testing.
- Functional verification.
- Graphical interface testing.
- Authorization and operational boundary testing.
- CPU and memory observations.
- Application-state protection.
- SHA-256 integrity verification.
- Isolated recovery testing.
- External backup verification.
- Release privacy review.
- Transparent GitHub release documentation.

Comprehensive benchmarking will consolidate and extend these evaluations during Version 2.3.

Additional interim releases may be introduced whenever necessary to distribute development workloads, reduce implementation complexity, or establish more reliable development foundations.

## Revised Development Philosophy

VERRAL's development progression is guided by seven complementary objectives:

1. Understand.
2. Simplify.
3. Discover.
4. Detect.
5. Connect.
6. Evaluate.
7. Coordinate.

Each phase establishes a foundation for subsequent development.

The original philosophical question remains central to the project:

**How can an intelligent system exercise judgment while remaining accountable to the principles that govern its actions?**

VERRAL continues to explore this question through the development of increasingly capable, evidence-driven, and accountable cybersecurity investigation systems.

The objective is not simply to integrate more cybersecurity tools.

It is to develop a cohesive investigative framework capable of collecting, connecting, interpreting, and ultimately coordinating security evidence under appropriate human oversight.

## Roadmap Disclaimer

All future versions and capabilities described in this roadmap represent proposed development objectives.

Implementation details, dependencies, version assignments, and development priorities may change based on technical feasibility, verification results, resource requirements, security considerations, and community feedback.

No future release dates are guaranteed.

VERRAL v1.1.0 remains the current public release.

---

**VERRAL — Created by Chris Connell**

*Understand. Simplify. Discover. Detect. Connect. Evaluate. Coordinate.*

*Intelligence guided by evidence, integrity, and accountability.*

---

## Previous Roadmaps and Historical Release Documentation

The documentation below is preserved as a historical record of VERRAL's development, previous strategic objectives, published releases, and verification milestones.

The revised strategic development roadmap above supersedes earlier proposed version assignments without removing their historical significance.

---
# VERRAL — Proposed Development Roadmap

**Verifiable Evidence Review, Reporting and Audit Logs**

*Intelligence guided by evidence, integrity, and accountability.*

**Creator:** Chris Connell  
**Current public release:** v1.1.0  
**Roadmap updated:** December 22, 2026

[Current Release — VERRAL v1.1.0](https://github.com/CarmelPeanut/VERRAL/releases/tag/v1.1.0)

## Development Direction

Following the release of VERRAL v1.1.0, the next phase of development will focus on accessibility, investigative efficiency, expanded cybersecurity intelligence, and progressively supervised AI autonomy.

Rather than immediately expanding the framework's technical capabilities, development will first prioritize helping users understand and effectively operate its existing tools.

Two interim releases are proposed before the introduction of Version 2.0.

## Proposed Release Roadmap

| Version | Development focus | Status |
| --- | --- | --- |
| v1.1.0 | Integrated Purple Team Framework | Released |
| v1.1.1 | Guided Investigation and Education | Planned |
| v1.2.1 | Environment Flexibility and Workflow Optimization | Planned |
| v2.0 | Expanded Intelligence and Benchmarking | Planned |
| v2.1 | Supervised AI Autonomy | Planned |

All proposed features remain subject to implementation, testing, integrity verification, and release approval.

## Version 1.1.1 — Guided Investigation and Education

**Development objective: Understand the tools.**

Version 1.1.1 will focus on making VERRAL's existing cybersecurity capabilities more accessible to users with limited practical cybersecurity experience without obstructing experienced investigators.

### Proposed Features

- Optional Guided Investigation mode.
- Step-by-step Red Team investigation workflows.
- Step-by-step Blue Team investigation workflows.
- Guided Purple Team evidence correlation.
- Contextual explanations of existing cybersecurity tools.
- Explanations of the purpose of individual investigative steps.
- Guidance on interpreting network observations.
- Guidance on interpreting assessment reports.
- Context-sensitive AI tutoring.
- Integrated localhost and controlled laboratory practice.
- Reduced navigation during guided investigations.
- Optional educational assistance that experienced users can disable.

The educational component will help users understand:

- What each cybersecurity tool does.
- Why an investigative operation is performed.
- How to interpret its results.
- What constitutes supporting evidence.
- How different observations relate to one another.
- The distinction between a potential security concern and a confirmed vulnerability.

### Development Boundaries

Version 1.1.1 is intended to remain a lightweight usability and educational release.

It will utilize existing cybersecurity tools and preserve established authorization mechanisms.

New cybersecurity tool suites and expanded autonomous execution are outside the intended scope of this release.

## Version 1.2.1 — Environment Flexibility and Workflow Optimization

**Development objective: Simplify operation.**

Version 1.2.1 will focus on making VERRAL more adaptable to different authorized assessment environments while improving investigative efficiency.

### Proposed Features

- Adjustable local assessment endpoints.
- Improved localhost configuration flexibility.
- Configurable authorized laboratory environments.
- Saved environment profiles.
- Improved target and endpoint management.
- Enhanced Red Team and Blue Team evidence correlation.
- Improved Purple Team investigative workflows.
- Reduced navigation between application components.
- Graphical interface optimization.
- Improved evidence handoff between investigative tools.
- Lightweight usability benchmarking.

### Development Objectives

- Reduce unnecessary operational complexity.
- Improve flexibility across authorized environments.
- Reduce repetitive configuration tasks.
- Improve continuity between investigative operations.
- Evaluate practical usability improvements.
- Preserve the framework's lightweight architecture.

Environment flexibility will remain subject to explicit authorization and applicable operational boundaries.

## Version 2.0 — Expanded Intelligence and Benchmarking

**Development objective: Expand capabilities.**

Version 2.0 will represent a major expansion of VERRAL's cybersecurity intelligence and evidence-gathering capabilities.

Building upon the accessibility and workflow improvements introduced in the interim releases, Version 2.0 will explore additional intelligence sources and more comprehensive evidence correlation.

### Proposed Features

- Passive Open-Source Intelligence (OSINT) integration.
- Lightweight web crawler integration.
- Additional structured intelligence sources.
- Web-based evidence collection within authorized scope.
- Expanded cross-tool evidence correlation.
- Improved AI-assisted intelligence interpretation.
- Enhanced investigative reporting.
- Comprehensive performance benchmarking.
- Local AI model evaluation.
- Expanded reproducible testing environments.

### Proposed Benchmarking Categories

| Category | Evaluation objective |
| --- | --- |
| Graphical interface | Responsiveness, navigation efficiency, and usability |
| Artificial intelligence | Interpretation accuracy, reliability, and evidence grounding |
| Red Team | Observation accuracy and assessment efficiency |
| Blue Team | Network evidence accuracy and processing efficiency |
| Purple Team | Cross-tool evidence correlation and investigative usefulness |
| Resource utilization | CPU, memory, and processing requirements |
| Reporting | Consistency, accuracy, and evidence traceability |
| Authorization | Reliability of operational boundary enforcement |
| Human workflow | Investigation time and quality compared with manual evidence review |

Benchmarking will aim to evaluate VERRAL using reproducible test environments, documented methodologies, and measurable criteria.

Where practical, Version 1.1 will serve as a historical comparison baseline.

Additional cybersecurity tool integrations may be considered following the Version 2.0 benchmarking phase.

## Version 2.1 — Supervised AI Autonomy

**Development objective: Increase AI autonomy.**

Version 2.1 will explore the transition from primarily human-directed investigative operations toward increasingly AI-assisted investigative planning and supervised execution.

### Proposed Features

- Parameter-driven security investigations.
- AI-assisted investigative planning.
- Context-aware tool selection.
- Coordinated execution of authorized cybersecurity tools.
- Persistent investigative memory.
- Evidence-driven recommendations.
- Adaptive investigative workflows.
- Adjustable levels of AI autonomy.
- Human-supervised operational management.
- Integrated investigation progress tracking.
- Expanded auditability of AI-generated decisions.
- Comparative benchmarking against earlier versions.

### Conceptual Investigative Workflow

```text
Human Investigator
        |
        v
Investigation Parameters
        |
        v
AI-Assisted Investigation Planning
        |
        v
Authorization and Scope Validation
        |
        v
Supervised Tool Coordination
        |
        v
Evidence Collection
        |
        v
Evidence Correlation and Interpretation
        |
        v
AI-Assisted Recommendations
        |
        v
Human Review and Reporting
```

The objective is to increase the AI's ability to coordinate investigative activities while maintaining human oversight, operational authorization, evidence integrity, and accountability.

Increased AI autonomy does not imply unrestricted operational authority.

## Development Philosophy

VERRAL's proposed development roadmap follows four progressive objectives:

1. Understand the tools.
2. Simplify their operation.
3. Expand their capabilities.
4. Increase supervised AI autonomy.

Each development phase is intended to establish a reliable foundation for the next.

The framework will continue to prioritize:

- Authorization.
- Evidence-based reasoning.
- Accountability.
- Integrity.
- Human oversight.
- Modularity.
- Operational reliability.
- Educational accessibility.
- Privacy-conscious evidence handling.
- Efficient resource utilization.

The original philosophical question remains central to the project:

**How can an intelligent system exercise judgment while remaining accountable to the principles that govern its actions?**

VERRAL continues to explore this question through the practical development of an AI-assisted cybersecurity framework.

## Development and Release Methodology

Future releases will continue to emphasize:

- Incremental software development.
- Preservation of established functionality.
- Regression testing.
- Explicit development checkpoints.
- SHA-256 integrity verification.
- Isolated recovery testing.
- External backup verification.
- Release privacy review.
- Transparent documentation of capabilities and limitations.

New functionality will be evaluated before being represented as an established capability.

Regression testing, usability evaluation, and performance benchmarking will remain distinct forms of verification.

## Roadmap Disclaimer

This roadmap represents proposed development objectives rather than completed functionality or guaranteed release commitments.

Features, implementation details, development priorities, and version schedules may change based on technical feasibility, testing results, security considerations, and community feedback.

VERRAL v1.1.0 remains the current public release.

---

**VERRAL — Created by Chris Connell**

*Understand. Investigate. Correlate. Evolve.*

---

## Published Release History and Historical Documentation

The documentation below preserves VERRAL's previous releases, development milestones, verification results, and original project history.

The proposed roadmap above supplements rather than replaces the existing documentation.

---
# VERRAL v1.1.0 — Official Release Update

**Verifiable Evidence Review, Reporting and Audit Logs**

*Less navigation. More investigation.*

![Version](https://img.shields.io/badge/version-1.1.0-blue)
![License](https://img.shields.io/badge/license-GPL--3.0-green)
![Regression Checks](https://img.shields.io/badge/regression%20checks-1598%20passed-brightgreen)
![Release](https://img.shields.io/badge/release-published-brightgreen)
![AI](https://img.shields.io/badge/AI-Local%20Inference-purple)

**Creator:** Chris Connell  
**Release date:** December 21, 2026  
**Current version:** 1.1.0  
**Release status:** Official public release

[Download VERRAL v1.1.0](https://github.com/CarmelPeanut/VERRAL/releases/tag/v1.1.0)

## Overview

VERRAL v1.1.0 represents the next evolutionary step in the development of a locally hosted, modular AI-assisted purple team cybersecurity assessment framework.

Building upon the verified foundation of Version 1.0.0, this release focuses on improving investigative workflows, operational usability, target management, evidence correlation, and the overall user experience.

The objective of this release is to allow investigators to spend less time navigating between application components and more time examining, interpreting, and correlating security evidence.

## What's New in Version 1.1.0

### Enhanced Graphical Experience

- Distinct Red Team, Blue Team, and Purple Team color schemes.
- Improved visual identification of operational modes.
- Appearance switching.
- Improved investigative navigation.
- More integrated graphical assessment workflows.

### Target Enrollment and Authorization

- Improved target enrollment workflows.
- Enhanced target management.
- Improved authorization management.
- Laboratory policy configuration.
- Laboratory scope validation.
- Laboratory policy previews.
- Improved operational boundary management.

### Network Traffic Investigation

- Improved network capture workflows.
- Capture limit controls.
- Endpoint management improvements.
- Enhanced network evidence review.
- Improved integration between assessment and investigation workflows.

### Purple Team Evidence Correlation

- Improved correlation between active reconnaissance and passive network observations.
- Enhanced evidence handoff between assessment workflows.
- More integrated investigative processes.
- Reduced unnecessary navigation between application components.
- Continued separation of verified observations, potential concerns, and confirmed findings.

### Application Integrity and Accountability

- Continued protection of application configuration and authorization records.
- Preservation of established audit mechanisms.
- Improved operational consistency.
- Development integrity verification.
- Regression testing of existing functionality.
- Verified external backup and recovery.
- Public release privacy review.

## Operational Modes

| Mode | Primary function |
| --- | --- |
| Red Team | Authorized active network reconnaissance and security assessment using Nmap. |
| Blue Team | Network traffic observation and defensive evidence investigation using TShark. |
| Purple Team | Correlation and integrated review of offensive and defensive security evidence. |

Each operational mode incorporates a distinct visual identity while retaining the framework's foundational principles of authorization, evidence, integrity, and accountability.

## Version 1.1.0 Release Verification

| Verification category | Reported result |
| --- | --- |
| Development regression checks | 1,598 passed |
| Public release files reviewed | 90 |
| Red Team color scheme | PASS |
| Blue Team color scheme | PASS |
| Purple Team color scheme | PASS |
| Graphical workflow verification | PASS |
| Fresh installation verification | PASS |
| Dependency verification | PASS |
| Development integrity verification | PASS |
| Windows external backup verification | PASS |
| Public release privacy review | PASS |
| Remote GitHub commit verification | PASS |
| Remote GitHub version tag verification | PASS |
| Official GitHub release publication | PASS |

These results represent internal development and release verification. They do not establish independent security certification, formal performance benchmarks, or comprehensive vulnerability detection accuracy.

## Development Progress

| Development milestone | Reported verification |
| --- | ---: |
| Original AI Pentester foundation | 466 |
| Application reliability expansion | 818 |
| Application-state protection | 1,181 |
| VERRAL v1.0.0 | 1,473 |
| **VERRAL v1.1.0** | **1,598** |

Version 1.1.0 represents an increase of 125 reported regression checks over Version 1.0.0.

These figures represent separate development checkpoints and potentially overlapping verification scopes. They should not be added together or interpreted as independent performance benchmarks.

## Release History

| Version | Release date | Primary milestone |
| --- | --- | --- |
| AI Pentester | December 2026 | Original development foundation |
| VERRAL v1.0.0 | December 21, 2026 | Initial public purple team framework |
| VERRAL v1.1.0 | December 21, 2026 | Enhanced investigative workflows, authorization, and evidence correlation |

## Project Philosophy

VERRAL continues to explore its original philosophical question:

**How can an intelligent system exercise judgment while remaining accountable to the principles that govern its actions?**

The framework maintains a distinction between intelligence and operational authority.

Artificial intelligence may assist with interpreting evidence, identifying potential concerns, and recommending actions without possessing unrestricted authority to execute them.

Version 1.1.0 extends this philosophy by improving how human investigators interact with security evidence and AI-assisted interpretations.

## Core Design Principles

- Authorization before operational execution.
- Evidence before conclusions.
- Accountability through auditable activity.
- Integrity through verification.
- Human oversight of artificial intelligence.
- Privacy-conscious evidence handling.
- Modularity and operational reliability.
- Transparency regarding capabilities and limitations.

## Installation and Availability

VERRAL v1.1.0 is publicly available through GitHub.

- Repository: https://github.com/CarmelPeanut/VERRAL
- Latest release: https://github.com/CarmelPeanut/VERRAL/releases/tag/v1.1.0

Refer to the repository's installation documentation for dependency requirements, configuration, initialization, and application launch instructions.

VERRAL continues to support local AI inference through Ollama, with Qwen 2.5 3B serving as the tested development model.

## Future Development

Potential areas of future development include:

- Formal performance benchmarking.
- AI interpretation accuracy evaluation.
- Expanded evidence correlation.
- Additional cybersecurity tool integration.
- Enhanced defensive investigation capabilities.
- Improved forensic evidence management.
- Alternative local language models.
- Application performance optimization.
- Independent security review.
- Community feedback and contributions.

Future development will continue to prioritize a lightweight, modular architecture without unnecessarily compromising established functionality.

## Responsible Use

VERRAL is intended for authorized cybersecurity assessment, education, research, defensive investigation, and controlled laboratory experimentation.

All network assessment and traffic capture activities must remain within explicitly authorized boundaries.

AI-generated interpretations require human review.

VERRAL remains an experimental cybersecurity framework and is not a replacement for qualified security professionals or independently validated enterprise security solutions.

## Creator and Development Attribution

**Chris Connell — Creator and Project Director**

VERRAL was conceived and directed by Chris Connell, with ChatGPT assisting in software architecture, implementation, debugging, testing, documentation, and release preparation.

The project demonstrates an ongoing collaboration between human-directed conceptual development and AI-assisted software engineering.

## License

Copyright © 2026 Chris Connell.

VERRAL is distributed under the GNU General Public License, Version 3 only (GPL-3.0-only).

Refer to the repository's LICENSE file for complete license terms.

---

**VERRAL v1.1.0**

*Less navigation. More investigation.*

*Intelligence guided by evidence, integrity, and accountability.*

---

## Historical Release Documentation

The documentation below is preserved as a historical record of VERRAL's development.

Previous version information, verification results, capabilities, and development objectives reflect their respective release checkpoints and may have been superseded by Version 1.1.0.

---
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


## Release 1.1.1 — Guided Investigation and Education

**Automate. Investigate. Educate.**

- Interactive guided investigation workspace.
- Integrated cybersecurity lessons and practice exercises.
- Contextual Red, Blue, and Purple Team guidance.
- AI Tutor mode powered by local Ollama.
- Expanded Tutor response allowance of 1,536 tokens.
- Follow-up educational conversations.
- Integrated Ollama connection instructions.
- Optional learning guidance.
- Redesigned dashboard illustration.
- Clear Red Team workspace identification.
- Existing authorization and audit protections preserved.

### Verification

- 1,646 regression tests passed.
- Learning and Tutor graphical workflows verified.
- Live Ollama Tutor response verified.

Tutor responses may reach their generation limit.
Users can request examples or additional explanations
through follow-up questions.

This release remains focused on lightweight,
accessible cybersecurity investigation and education.

**Less navigation, more investigation.**

## Release 1.1.2 — Enhanced Blue Team Investigation

VERRAL expands its Blue Team investigation workspace while
maintaining its philosophy of less navigation, more investigation.

### New capabilities

- Team-specific settings and workspace shortcuts.
- Integrated TShark Packet Explorer for offline PCAP and PCAPNG evidence.
- Packet inspection, protocol filtering and search.
- Advanced endpoint, port, length and time filtering.
- Protocol, endpoint, conversation and timeline statistics.
- Selected packet evidence export with SHA-256 attribution.
- Evidence handoff to Purple Team correlation.
- AI-assisted interpretation through the educational Tutor workspace.
- Preservation of original raw capture evidence.

### Verification

- 1,714 development regression tests passed.
- Graphical workflow smoke tests passed.
- Local Ollama response delivery verified.
- Nine synthetic offline performance benchmark runs passed.

### Performance baseline

On the tested Linux virtual machine with four logical CPUs,
5,000 synthetic DNS packets were analyzed in an average of
0.444 seconds.

Average throughput was approximately 11,369 packets per second.
Python peak memory was 26 MiB and child-process peak memory
was 163.4 MiB.

These controlled measurements exclude GUI and AI inference
overhead and are not representative of every capture workload.

Automate. Investigate. Educate.
