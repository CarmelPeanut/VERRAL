"""AI performance presets for different hosting environments."""

from dataclasses import dataclass
from types import MappingProxyType


@dataclass(frozen=True)
class HardwareProfile:
    name: str
    label: str
    context_window: int
    history_messages: int
    history_characters: int
    chat_token_limit: int
    assessment_token_limit: int
    selection_token_limit: int


PROFILES = MappingProxyType({
    "lightweight": HardwareProfile(
        "lightweight",
        "Lightweight",
        4096,
        6,
        6000,
        256,
        768,
        64
    ),
    "balanced": HardwareProfile(
        "balanced",
        "Balanced",
        8192,
        12,
        12000,
        512,
        1024,
        64
    ),
    "performance": HardwareProfile(
        "performance",
        "Performance",
        16384,
        24,
        24000,
        1024,
        2048,
        128
    )
})


def get_profile(name):
    if name not in PROFILES:
        raise ValueError("Unknown AI performance profile")

    return PROFILES[name]


def recommended_generation_settings(name):
    profile = get_profile(name)

    return {
        "chat_token_limit": profile.chat_token_limit,
        "assessment_token_limit": profile.assessment_token_limit,
        "tool_selection_token_limit": profile.selection_token_limit
    }
