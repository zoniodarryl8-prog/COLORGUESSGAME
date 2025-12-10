import random

#COLOR OPTIONS
COLOR_OPTIONS = {
    # Primary Colors (Easy)
    "Red": "#FF0000",
    "Blue": "#0000FF",
    "Yellow": "#FFFF00",

    # Secondary Colors
    "Green": "#00FF00",
    "Orange": "#FFA500",
    "Purple": "#800080",

    # Light / pastel variants (Easy)
    "LightRed": "#FF6666",
    "LightBlue": "#ADD8E6",
    "LightYellow": "#FFFF99",
    "LightGreen": "#90EE90",
    "LightOrange": "#FFB347",
    "Lavender": "#E6E6FA",
    "Pink": "#FFC0CB",
    "Peach": "#FFDAB9",
    "Mint": "#AAF0D1",
    "SkyBlue": "#87CEEB",
    "Coral": "#FF7F50",
    "Gold": "#FFD700",
    "Beige": "#F5F5DC",
    "Salmon": "#FA8072",
    "PowderBlue": "#B0E0E6",

    # Tertiary / Hard / Out of this world
    "Turquoise": "#40E0D0",
    "Teal": "#008080",
    "Indigo": "#4B0082",
    "Magenta": "#FF00FF",
    "Cyan": "#00FFFF",
    "DeepSkyBlue": "#00BFFF",
    "SlateBlue": "#6A5ACD",
    "DarkViolet": "#9400D3",
    "RoyalBlue": "#4169E1",
    "DarkMagenta": "#8B008B",
    "DarkTurquoise": "#00CED1",
    "Chocolate": "#D2691E",
    "DarkOrange": "#FF8C00",
    "MediumPurple": "#9370DB",
    "Violet": "#EE82EE",
    "DeepPink": "#FF1493"
}

# DIFFICULTY POOLS
easy_colors = [
    "Red", "Blue", "Yellow",
    "Green", "Orange", "Purple",
    "LightRed", "LightBlue", "LightYellow",
    "LightGreen", "LightOrange", "Pink",
    "SkyBlue", "Gold", "Violet", "Chocolate",

]

intermediate_colors = [
    "Green", "Orange", "Purple",
    "LightGreen", "LightOrange", "Lavender", "Violet",
    "DeepPink", "Chocolate", "DarkOrange", "MediumPurple",
    "Cyan", "Turquoise", "Teal"
]

hard_colors = [
    "Turquoise", "Teal", "Indigo", "Magenta", "Cyan",
    "DeepSkyBlue", "SlateBlue", "DarkViolet", "RoyalBlue",
    "DarkMagenta", "DarkTurquoise", "Chocolate", "DarkOrange",
    "MediumPurple", "Violet", "DeepPink", "Pink", "Peach"
]

# GENERATE COLOR DATA
color_data = {}

DIFFICULTY_MAP = {
    "Easy": easy_colors,
    "Intermediate": intermediate_colors,
    "Hard": hard_colors,
}

for color, hex_value in COLOR_OPTIONS.items():
    available_difficulties = []

    # Determine ALL difficulties the color belongs to
    for diff_name, color_list in DIFFICULTY_MAP.items():
        if color in color_list:
            available_difficulties.append(diff_name)

    # Determine the primary pool for drawing choices
    if "Easy" in available_difficulties:
        primary_pool = [c for c in easy_colors if c != color]
    elif "Intermediate" in available_difficulties:
        primary_pool = [c for c in intermediate_colors if c != color]
    elif "Hard" in available_difficulties:
        primary_pool = [c for c in hard_colors if c != color]
    else:
        primary_pool = list(COLOR_OPTIONS.keys())
        primary_pool.remove(color)

    # Generate choices from the determined pool (3 choices + 1 correct)
    choices = random.sample(primary_pool, min(3, len(primary_pool)))
    choices.append(color)
    random.shuffle(choices)

    # Store the final structure
    color_data[color] = {
        "difficulty": available_difficulties,
        "choices": choices
    }