
import math
from urllib.parse import urlsplit

from config.settings_manager import get_default_settings
from config.target_validator import validate_scope


def validate_settings(settings):
    """Validate configuration structure and field values."""

    errors = []
    defaults = get_default_settings()

    if not isinstance(settings, dict):
        return ["Settings must be a dictionary"]

    if set(settings) != set(defaults):
        return ["Invalid configuration sections"]

    if type(settings["version"]) is not int:
        errors.append("Version must be an integer")

    elif settings["version"] != 1:
        errors.append("Unsupported configuration version")

    for section in ("ai", "scanner", "security", "appearance"):

        if not isinstance(settings[section], dict):
            errors.append(f"{section} must be a dictionary")

        elif section == "appearance":
            if not (
                {"theme"} <= set(settings[section])
                <= {"theme", "color_scheme", "startup_view"}
            ):
                errors.append("Invalid fields in appearance")

        elif section == "ai":
            expected = set(defaults[section])

            if set(settings[section]) not in (
                expected,
                expected - {"hardware_profile"}
            ):
                errors.append("Invalid fields in ai")

        elif set(settings[section]) != set(defaults[section]):
            errors.append(f"Invalid fields in {section}")

    if errors:
        return errors

    ai = settings["ai"]
    scanner = settings["scanner"]
    security = settings["security"]
    appearance = settings["appearance"]

    if appearance.get("startup_view", "workspace") not in (
        "workspace", "dashboard"
    ):
        errors.append("Invalid startup view")

    from config.ai_profiles import PROFILES

    profile = ai.get("hardware_profile", "balanced")

    if not isinstance(profile, str) or profile not in PROFILES:
        errors.append("Invalid AI hardware profile")

    if ai["provider"] != "ollama":
        errors.append("Unsupported AI provider")

    model = ai["model"]

    if (
        not isinstance(model, str)
        or not model.strip()
        or len(model) > 200
        or any(c.isspace() for c in model)
    ):
        errors.append("Invalid AI model name")

    endpoint = ai["endpoint"]

    try:
        if not isinstance(endpoint, str):
            raise ValueError()

        if any(c.isspace() for c in endpoint):
            raise ValueError()

        parsed = urlsplit(endpoint)

        if (
            parsed.scheme not in ("http", "https")
            or not parsed.hostname
            or parsed.username is not None
            or parsed.password is not None
            or parsed.query
            or parsed.fragment
            or parsed.path not in ("", "/")
        ):
            raise ValueError()

        if parsed.port is not None:
            if not 1 <= parsed.port <= 65535:
                raise ValueError()

        from config.ai_endpoint import require_local_ai_endpoint

        require_local_ai_endpoint(endpoint)

    except (ValueError, TypeError):
        errors.append("Invalid Ollama endpoint")

    integer_limits = {
        "connection_timeout": (1, 60),
        "read_timeout": (10, 600),
        "selection_read_timeout": (10, 180),
        "chat_token_limit": (64, 2048),
        "assessment_token_limit": (128, 4096),
        "tool_selection_token_limit": (32, 256)
    }

    for field, (minimum, maximum) in integer_limits.items():

        value = ai[field]

        if (
            type(value) is not int
            or not minimum <= value <= maximum
        ):
            errors.append(
                f"{field} must be between "
                f"{minimum} and {maximum}"
            )

    for field in (
        "chat_temperature",
        "assessment_temperature",
        "selection_temperature"
    ):

        value = ai[field]

        if (
            type(value) not in (int, float)
            or not 0 <= value <= 1
            or not math.isfinite(value)
        ):
            errors.append(f"Invalid {field}")

    timeout = scanner["timeout"]

    if type(timeout) is not int or not 10 <= timeout <= 600:
        errors.append("Invalid scanner timeout")

    if appearance["theme"] not in ("dark", "light", "system"):
        errors.append("Invalid appearance theme")

    if appearance.get("color_scheme", "blue") not in (
        "red", "blue", "purple"
    ):
        errors.append("Invalid team color scheme")

    if not validate_scope(
        security["authorized_target"]
    )[0]:
        errors.append("Target is outside the current authorized scope")

    return errors


if __name__ == "__main__":

    errors = validate_settings(get_default_settings())

    if errors:

        print("[FAIL] Default configuration is invalid")

        for error in errors:
            print(error)

        raise SystemExit(1)

    print("[PASS] Default configuration is valid")
