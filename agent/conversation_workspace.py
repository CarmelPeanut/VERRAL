"""Restore and persist independent AI workspace conversations."""

from agent.conversation_store import (
    MODES, LOCAL_EVIDENCE_PLACEHOLDER
)


def assistant_label(mode):
    if mode not in MODES:
        raise ValueError("Unknown AI workspace")

    return {
        "Chat": "AI",
        "Agent": "Agent",
        "Tutor": "Tutor"
    }[mode]


def render_message(mode, message):
    speaker = (
        "You" if message["role"] == "user"
        else assistant_label(mode)
    )

    text = f"{speaker}:\n{message['content']}\n\n"

    if (
        message["role"] == "assistant"
        and message.get("status") == "interrupted"
    ):
        text += "[Generation stopped by user.]\n\n"

    return text


def restore_workspace(store, mode, system_prompt):
    if not isinstance(system_prompt, str) or not system_prompt.strip():
        raise ValueError("Missing system prompt")

    messages = store.load(mode)

    output = "".join(
        render_message(mode, message)
        for message in messages
    )

    return [
        {"role": "system", "content": system_prompt}
    ] + messages, output


def persist_workspace(store, mode, messages):
    if not isinstance(messages, list) or not messages:
        raise ValueError("Missing conversation context")

    if messages[0].get("role") != "system":
        raise ValueError("Missing system context")

    store.replace(mode, messages[1:])


def mark_interrupted_turn(messages, partial):
    """Keep the question and incomplete response."""

    if not isinstance(partial, str):
        raise ValueError("Invalid partial response")

    if (
        not messages
        or messages[-1].get("role") != "user"
        or messages[-1].get("status") == "interrupted"
    ):
        raise ValueError("No active question")

    messages[-1] = {
        **messages[-1],
        "status": "interrupted"
    }

    response = {
        "role": "assistant",
        "content": partial if partial.strip()
        else "No response received.",
        "status": "interrupted"
    }

    messages.append(response)

    return response


def model_context(messages):
    """Exclude interrupted turns from automatic AI context."""

    return [
        {
            "role": message["role"],
            "content": (
                LOCAL_EVIDENCE_PLACEHOLDER
                if message.get("local_only") is True
                else message["content"]
            )
        }
        for message in messages
        if message.get("status", "complete") == "complete"
    ]
