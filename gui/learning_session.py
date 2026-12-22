"""Session-local guided investigation state."""

from dataclasses import dataclass, field

from gui.guided_content import get_topics


WORKSPACES = {
    "red": "Scanner",
    "blue": "Blue Team",
    "purple": "Purple Team",
    "review": "Reports"
}


@dataclass
class LearningSession:
    enabled: bool = True
    topic: str = "red"
    completed: set = field(default_factory=set)
    requested_topic: str | None = None

    def choose(self, topic):
        if topic not in get_topics():
            raise ValueError("Unknown learning topic")

        self.topic = topic

    def mark_complete(self, topic):
        if topic not in get_topics():
            raise ValueError("Unknown learning topic")

        self.completed.add(topic)

    def progress(self):
        return len(self.completed), len(get_topics())

    def next_topic(self):
        topics = get_topics()
        index = topics.index(self.topic)
        self.topic = topics[min(index + 1, len(topics) - 1)]
        return self.topic

    def request_workspace(self):
        if not self.enabled:
            raise RuntimeError("Learning guidance is disabled")

        self.requested_topic = self.topic
        return WORKSPACES[self.topic]

    def consume_request(self, topic):
        if self.requested_topic == topic:
            self.requested_topic = None
            return True

        return False


def get_learning_session(window):
    session = getattr(window, "_learning_session", None)

    if session is None:
        session = LearningSession()
        window._learning_session = session

    return session
