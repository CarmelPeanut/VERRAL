"""AI performance profile settings widget."""

import customtkinter as ctk

from config.ai_profiles import PROFILES, get_profile


class HardwareProfileField(ctk.CTkOptionMenu):

    def __init__(self, master, **kwargs):
        super().__init__(
            master,
            values=[
                profile.label
                for profile in PROFILES.values()
            ],
            **kwargs
        )

    def get(self):
        return super().get().lower()

    def set(self, value):
        super().set(get_profile(value.lower()).label)

    def delete(self, first, last=None):
        pass

    def insert(self, index, value):
        self.set(value)
