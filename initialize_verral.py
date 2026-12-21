"""Initialize a new VERRAL installation without replacing existing settings."""

from pathlib import Path

from config.settings_manager import (
    initialize_settings,
    load_settings_strict
)

from config.authorization_manager import (
    initialize_registry,
    load_registry,
    is_authorized
)


def main():

    root = Path(__file__).resolve().parent

    settings = root / "config" / "settings.json"
    registry = root / "config" / "authorized_targets.json"

    for path in (settings, registry):

        if path.is_symlink():
            raise RuntimeError(
                f"Unexpected symbolic link: {path.name}"
            )

    if settings.exists():
        load_settings_strict()

    if registry.exists():
        load_registry()

    fresh_install = not settings.exists() and not registry.exists()

    initialize_settings()
    initialize_registry()

    configuration = load_settings_strict()
    load_registry()

    if fresh_install:

        if configuration["security"]["authorized_target"] != "127.0.0.1":
            raise RuntimeError("Unexpected initial target")

        if not is_authorized("127.0.0.1"):
            raise RuntimeError("Initial authorization validation failed")

    print("VERRAL initialization: PASS")
    print("Existing configuration preserved.")
    print("No network assessments initiated.")


if __name__ == "__main__":
    main()
