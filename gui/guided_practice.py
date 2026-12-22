"""Offline cybersecurity practice exercises."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Exercise:
    evidence: str
    question: str
    choices: tuple
    correct_index: int
    explanation: str


EXERCISES = {
    "red": Exercise(
        evidence="127.0.0.1 | TCP 8000 | Open | HTTP",
        question="What does this observation establish?",
        choices=(
            "The computer has been compromised.",
            "An HTTP service is reachable on port 8000.",
            "A confirmed vulnerability exists."
        ),
        correct_index=1,
        explanation=(
            "An open port confirms service accessibility. "
            "Additional evidence is required to establish a vulnerability."
        )
    ),

    "blue": Exercise(
        evidence=(
            "127.0.0.1:49152 -> 127.0.0.1:8000 | TCP"
        ),
        question="What does this packet observation describe?",
        choices=(
            "An observed communication between two endpoints.",
            "Proof of malicious activity.",
            "A confirmed software vulnerability."
        ),
        correct_index=0,
        explanation=(
            "Network packets describe communications. "
            "Their security significance depends on context."
        )
    ),

    "purple": Exercise(
        evidence=(
            "Assessment: TCP 8000 open\n"
            "Traffic: TCP communication observed on port 8000"
        ),
        question="What is the strongest supported conclusion?",
        choices=(
            "An attack has succeeded.",
            "Every service on the machine is secure.",
            "The two evidence sources agree about service activity."
        ),
        correct_index=2,
        explanation=(
            "Correlation strengthens an observation by connecting "
            "independent evidence sources."
        )
    ),

    "review": Exercise(
        evidence=(
            "Verified observation: HTTP service reachable.\n"
            "Confirmed vulnerabilities: None."
        ),
        question="How should this finding be reported?",
        choices=(
            "The HTTP service is confirmed exploitable.",
            "The service is reachable; further review may be appropriate.",
            "The entire system is confirmed secure."
        ),
        correct_index=1,
        explanation=(
            "A report should distinguish verified observations "
            "from possible concerns and unsupported conclusions."
        )
    )
}


def get_exercise(topic):
    return EXERCISES[topic]


def evaluate_answer(topic, index):
    exercise = get_exercise(topic)

    if type(index) is not int:
        raise ValueError("Invalid answer")

    if not 0 <= index < len(exercise.choices):
        raise ValueError("Invalid answer")

    return index == exercise.correct_index, exercise.explanation
