"""Lightweight educational content for guided investigations."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Lesson:
    title: str
    objective: str
    explanation: str
    example: str
    takeaway: str


LESSONS = {
    "red": Lesson(
        title="Red Team - Security Assessment",
        objective="Understand exposed network services.",
        explanation=(
            "Nmap identifies accessible ports and network services. "
            "An open port indicates that a service is reachable."
        ),
        example=(
            "In a local practice environment, a report might show "
            "TCP port 8000 open with an HTTP service."
        ),
        takeaway=(
            "An open port is an observation, not proof "
            "of a vulnerability."
        )
    ),

    "blue": Lesson(
        title="Blue Team - Traffic Analysis",
        objective="Understand network communications.",
        explanation=(
            "TShark interprets packet evidence, including "
            "addresses, protocols and communication patterns."
        ),
        example=(
            "Synthetic packet evidence may show a local application "
            "exchanging HTTP requests and responses."
        ),
        takeaway=(
            "Traffic observations require context before they "
            "can support security conclusions."
        )
    ),

    "purple": Lesson(
        title="Purple Team - Evidence Correlation",
        objective="Connect assessment findings and traffic evidence.",
        explanation=(
            "Correlation compares observations from different "
            "sources to establish relationships."
        ),
        example=(
            "An assessment identifies an HTTP service, while "
            "packet evidence shows communication with that service."
        ),
        takeaway=(
            "Agreement between evidence sources strengthens "
            "a finding but does not automatically establish a vulnerability."
        )
    ),

    "review": Lesson(
        title="Evidence and Reporting",
        objective="Distinguish evidence from interpretation.",
        explanation=(
            "VERRAL reports observations, potential concerns "
            "and confirmed findings separately."
        ),
        example=(
            "A service version may justify further review, "
            "but its presence alone does not confirm exploitation."
        ),
        takeaway=(
            "A reliable security report clearly identifies "
            "its evidence, limitations and uncertainties."
        )
    )
}


def get_lesson(topic):
    """Return an educational lesson by its topic."""
    return LESSONS[topic]


def get_topics():
    """Return the topics in their intended learning order."""
    return tuple(LESSONS)


WORKFLOWS = {
    "red": (
        "1. Review the displayed assessment target.\n"
        "2. Use a local practice environment you are authorized to test.\n"
        "3. Select Start Security Scan and review the authorization prompt.\n"
        "4. Read the accessible services and distinguish observations from vulnerabilities."
    ),

    "blue": (
        "1. Open Offline Analysis to examine existing packet evidence.\n"
        "2. Select a capture file you are authorized to inspect.\n"
        "3. Confirm permission and start analysis.\n"
        "4. Review protocols, endpoints and communication patterns.\n"
        "5. Use the correlation workspace to compare related evidence."
    ),

    "purple": (
        "1. Select the corresponding security assessment report.\n"
        "2. Use the transferred capture or select authorized packet evidence.\n"
        "3. Confirm authorization and start correlation.\n"
        "4. Review matching observations and unexplained differences."
    ),

    "review": (
        "1. Select a report from the Reports workspace.\n"
        "2. Review verified observations first.\n"
        "3. Separate AI interpretations from confirmed findings.\n"
        "4. Review recommendations and remaining uncertainties."
    )
}


def get_workflow(topic):
    return WORKFLOWS[topic]
