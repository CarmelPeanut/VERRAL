"""Bound model context without modifying persistent conversations."""

from agent.conversation_workspace import model_context


def build_model_context(messages, profile):

    history = model_context(messages)

    if (
        not history
        or history[0]["role"] != "system"
        or history[-1]["role"] != "user"
    ):
        raise ValueError("Missing active conversation context")

    system = history[0]
    current = history[-1]

    previous = history[1:-1]

    turns = []
    index = 0

    while index + 1 < len(previous):

        user = previous[index]
        assistant = previous[index + 1]

        if (
            user["role"] == "user"
            and assistant["role"] == "assistant"
        ):
            turns.append((user, assistant))
            index += 2
        else:
            index += 1

    remaining = max(
        0,
        profile.history_characters
        - len(system["content"])
        - len(current["content"])
    )

    selected = []
    count = 0

    for user, assistant in reversed(turns):

        size = (
            len(user["content"])
            + len(assistant["content"])
        )

        if count + 2 > profile.history_messages:
            break

        if size > remaining:
            break

        selected.append((user, assistant))

        count += 2
        remaining -= size

    result = [system]

    for user, assistant in reversed(selected):
        result.extend((user, assistant))

    result.append(current)

    return result
