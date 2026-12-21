"""Central application identity and release information."""

APP_NAME = "VERRAL"
VERSION = "1.0.0"
CREATOR = "Chris Connell"

DESCRIPTION = (
    "Locally hosted AI-assisted Purple Team "
    "security assessment framework"
)


def application_title():
    return f"{APP_NAME} v{VERSION}"


def application_info():
    return {
        "name": APP_NAME,
        "version": VERSION,
        "creator": CREATOR,
        "description": DESCRIPTION
    }


def about_text():
    return (
        f"{application_title()}\n\n"
        f"{DESCRIPTION}\n\n"
        f"Created by {CREATOR}"
    )
