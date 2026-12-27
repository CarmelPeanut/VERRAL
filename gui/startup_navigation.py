"""One-time startup navigation for VERRAL."""

STARTUP_DELAY_MS = 5000


def workspace_startup_enabled():
    from config.settings_manager import load_settings_strict

    try:
        settings = load_settings_strict()

        return settings["appearance"].get(
            "startup_view", "workspace"
        ) == "workspace"

    except (OSError, ValueError, RuntimeError, KeyError, TypeError):
        return False


class StartupNavigation:

    def __init__(self, scheduler, ready, navigate):
        self.scheduler = scheduler
        self.ready = ready
        self.navigate = navigate
        self.job = None
        self.started = False

    def start(self):
        if self.started:
            return False

        self.started = True
        self.job = self.scheduler.after(
            STARTUP_DELAY_MS,
            self.complete
        )
        return True

    def cancel(self, event=None):
        if self.job is None:
            return False

        job = self.job
        self.job = None
        self.scheduler.after_cancel(job)
        return True

    def complete(self):
        if self.job is None:
            return

        self.job = None

        if self.ready():
            self.navigate()


def cancel_startup_navigation(window):
    navigation = getattr(
        window, "_startup_navigation", None
    )

    if isinstance(navigation, StartupNavigation):
        navigation.cancel()
