"""VERRAL workstation color palettes."""

from copy import deepcopy


PALETTES = {
    "red": {
        "primary": ["#B52D42", "#A52C40"],
        "hover": ["#912337", "#C23D53"],
        "selected": ["#A52C40", "#B5344B"]
    },
    "blue": {
        "primary": ["#245CA6", "#245CA6"],
        "hover": ["#194983", "#3676C7"],
        "selected": ["#245CA6", "#3676C7"]
    },
    "purple": {
        "primary": ["#7543B5", "#7543B5"],
        "hover": ["#5C3198", "#9259D0"],
        "selected": ["#7543B5", "#9259D0"]
    }
}


ACCENT_FIELDS = {
    "CTkButton": {
        "fg_color": "primary",
        "hover_color": "hover"
    },
    "CTkCheckBox": {
        "fg_color": "primary",
        "hover_color": "hover"
    },
    "CTkRadioButton": {
        "fg_color": "primary",
        "hover_color": "hover"
    },
    "CTkSwitch": {
        "progress_color": "primary"
    },
    "CTkOptionMenu": {
        "fg_color": "primary",
        "button_color": "selected",
        "button_hover_color": "hover"
    },
    "CTkComboBox": {
        "button_color": "primary",
        "button_hover_color": "hover"
    },
    "CTkSlider": {
        "button_color": "primary",
        "button_hover_color": "hover"
    },
    "CTkProgressBar": {
        "progress_color": "primary"
    },
    "CTkSegmentedButton": {
        "selected_color": "selected",
        "selected_hover_color": "hover"
    },
    "CTkTabview": {
        "segmented_button_selected_color": "selected",
        "segmented_button_selected_hover_color": "hover"
    }
}


def build_team_theme(base, team):

    if team not in PALETTES:
        raise ValueError("Unknown team color scheme")

    theme = deepcopy(base)
    palette = PALETTES[team]

    for widget, fields in ACCENT_FIELDS.items():

        if widget not in theme:
            continue

        for field, color in fields.items():

            if field in theme[widget]:
                theme[widget][field] = deepcopy(palette[color])

    return theme
